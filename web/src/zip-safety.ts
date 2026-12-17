const MAX_ENTRIES = 4096;
const MAX_ENTRY_BYTES = 64 * 1024 * 1024;
const MAX_TOTAL_BYTES = 96 * 1024 * 1024;
const MAX_COMPRESSION_RATIO = 500;
const END_OF_CENTRAL_DIRECTORY = 0x06054b50;
const CENTRAL_FILE_HEADER = 0x02014b50;
const LOCAL_FILE_HEADER = 0x04034b50;

function fail(message: string): never {
  throw new Error(`Unsafe or invalid DOCX archive: ${message}`);
}

export function validateDocxArchive(buffer: ArrayBuffer): void {
  const bytes = new Uint8Array(buffer);
  const view = new DataView(buffer);
  const minimumEnd = Math.max(0, bytes.length - 65_557);
  let endOffset = -1;

  for (let offset = bytes.length - 22; offset >= minimumEnd; offset -= 1) {
    if (view.getUint32(offset, true) === END_OF_CENTRAL_DIRECTORY) {
      endOffset = offset;
      break;
    }
  }
  if (endOffset < 0) fail("ZIP directory is missing.");

  const diskNumber = view.getUint16(endOffset + 4, true);
  const directoryDisk = view.getUint16(endOffset + 6, true);
  const diskEntryCount = view.getUint16(endOffset + 8, true);
  const entryCount = view.getUint16(endOffset + 10, true);
  const directorySize = view.getUint32(endOffset + 12, true);
  const directoryOffset = view.getUint32(endOffset + 16, true);
  const commentLength = view.getUint16(endOffset + 20, true);
  if (endOffset + 22 + commentLength !== bytes.length) fail("ZIP comment bounds are invalid.");
  if (diskNumber !== 0 || directoryDisk !== 0 || diskEntryCount !== entryCount) {
    fail("Multi-disk archives are not supported.");
  }
  if (entryCount === 0 || entryCount > MAX_ENTRIES) fail("Archive entry count is outside the supported range.");
  if (directoryOffset + directorySize > endOffset) fail("ZIP directory bounds are invalid.");

  let offset = directoryOffset;
  let totalExpandedBytes = 0;
  let hasDocumentBody = false;
  const seenPaths = new Set<string>();
  const decoder = new TextDecoder("utf-8", { fatal: true });
  const ranges: [number, number][] = [];

  for (let index = 0; index < entryCount; index += 1) {
    if (offset + 46 > directoryOffset + directorySize) fail("ZIP directory entry is truncated.");
    if (view.getUint32(offset, true) !== CENTRAL_FILE_HEADER) fail("ZIP directory entry signature is invalid.");

    const flags = view.getUint16(offset + 8, true);
    const method = view.getUint16(offset + 10, true);
    const compressedBytes = view.getUint32(offset + 20, true);
    const expandedBytes = view.getUint32(offset + 24, true);
    const nameLength = view.getUint16(offset + 28, true);
    const extraLength = view.getUint16(offset + 30, true);
    const entryCommentLength = view.getUint16(offset + 32, true);
    const localOffset = view.getUint32(offset + 42, true);
    const entryEnd = offset + 46 + nameLength + extraLength + entryCommentLength;
    if (entryEnd > directoryOffset + directorySize) fail("ZIP directory entry bounds are invalid.");
    if (flags & 1) fail("Encrypted entries are not supported.");
    if (method !== 0 && method !== 8) fail("Unsupported compression method.");
    if (compressedBytes === 0xffffffff || expandedBytes === 0xffffffff || localOffset === 0xffffffff) {
      fail("ZIP64 archives are not supported in the browser workspace.");
    }

    const rawName = bytes.subarray(offset + 46, offset + 46 + nameLength);
    const path = decoder.decode(rawName);
    if (!path || /[\\\0]|^\/|^[A-Za-z]:/.test(path) || path.split("/").some((part) =>
      part === "." || part === ".." || part === "__proto__" || part === "constructor" || part === "prototype")) {
      fail("Archive contains an unsafe path.");
    }
    if (seenPaths.has(path)) fail("Archive contains duplicate paths.");
    seenPaths.add(path);
    if (path === "word/document.xml") hasDocumentBody = true;

    if (expandedBytes > MAX_ENTRY_BYTES) fail("A DOCX part exceeds the expanded-size limit.");
    if (method === 0 && compressedBytes !== expandedBytes) fail("Stored entry sizes disagree.");
    totalExpandedBytes += expandedBytes;
    if (totalExpandedBytes > MAX_TOTAL_BYTES) fail("The archive exceeds the expanded-size limit.");
    if (compressedBytes === 0 ? expandedBytes > 0 : expandedBytes / compressedBytes > MAX_COMPRESSION_RATIO) {
      fail("A DOCX part has an unsafe compression ratio.");
    }

    if (localOffset + 30 > directoryOffset || view.getUint32(localOffset, true) !== LOCAL_FILE_HEADER) {
      fail("Local ZIP entry header is invalid.");
    }
    const localNameLength = view.getUint16(localOffset + 26, true);
    const localExtraLength = view.getUint16(localOffset + 28, true);
    const dataOffset = localOffset + 30 + localNameLength + localExtraLength;
    if (dataOffset + compressedBytes > directoryOffset) fail("Compressed entry data exceeds its bounds.");
    if (nameLength !== localNameLength || rawName.some((byte, i) => bytes[localOffset + 30 + i] !== byte)
      || view.getUint16(localOffset + 6, true) !== flags || view.getUint16(localOffset + 8, true) !== method) {
      fail("Local ZIP header conflicts with the directory.");
    }
    if (!(flags & 8) && (view.getUint32(localOffset + 14, true) !== view.getUint32(offset + 16, true)
      || view.getUint32(localOffset + 18, true) !== compressedBytes
      || view.getUint32(localOffset + 22, true) !== expandedBytes)) {
      fail("Local ZIP size or checksum conflicts with the directory.");
    }
    ranges.push([localOffset, dataOffset + compressedBytes]);

    offset = entryEnd;
  }

  ranges.sort((a, b) => a[0] - b[0]);
  for (let i = 1; i < ranges.length; i++) {
    if (ranges[i][0] < ranges[i - 1][1]) fail("ZIP entries overlap.");
  }
  if (!hasDocumentBody) fail("The Word document body is missing.");
}
