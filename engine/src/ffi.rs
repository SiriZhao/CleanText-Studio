//! Owned, length-prefixed JSON result. ABI 1: caller lends input only during scan,
//! reads a 4-byte little endian length followed by UTF-8, then frees exactly once.
use crate::{scan, MAX_BYTES};
use std::{io, panic::catch_unwind, ptr, slice, str};

// Escaping control characters can multiply output size. Apply the bound
// while serializing, before another runtime allocates its own copy.
struct ResultBuffer(Vec<u8>);

impl io::Write for ResultBuffer {
    fn write(&mut self, bytes: &[u8]) -> io::Result<usize> {
        if self.0.len() + bytes.len() > MAX_BYTES * 2 + 4 {
            return Err(io::Error::other("structure output too large"));
        }
        self.0.extend_from_slice(bytes);
        Ok(bytes.len())
    }
    fn flush(&mut self) -> io::Result<()> {
        Ok(())
    }
}

#[no_mangle]
pub extern "C" fn cts_abi() -> u32 {
    1
}

#[cfg(target_arch = "wasm32")]
#[no_mangle]
pub extern "C" fn cts_alloc(len: usize) -> *mut u8 {
    if len > MAX_BYTES {
        return ptr::null_mut();
    }
    Box::into_raw(vec![0u8; len].into_boxed_slice()).cast()
}

/// # Safety
/// Input must point to len readable bytes until this function returns.
#[no_mangle]
pub unsafe extern "C" fn cts_scan(input: *const u8, len: usize) -> *mut u8 {
    encode(input, len, false)
}

/// # Safety
/// As for cts_scan, the input is borrowed for the duration of this call.
#[no_mangle]
pub unsafe extern "C" fn cts_row(input: *const u8, len: usize) -> *mut u8 {
    encode(input, len, true)
}

unsafe fn encode(input: *const u8, len: usize, row: bool) -> *mut u8 {
    if input.is_null() || len > MAX_BYTES {
        return ptr::null_mut();
    }
    catch_unwind(|| {
        let text = str::from_utf8(slice::from_raw_parts(input, len)).ok()?;
        let mut bytes = ResultBuffer(vec![0; 4]);
        if row {
            serde_json::to_writer(&mut bytes, &crate::pipe_row(text).ok()?).ok()?;
        } else {
            serde_json::to_writer(&mut bytes, &scan(text).ok()?).ok()?;
        }
        let mut bytes = bytes.0;
        let size = u32::try_from(bytes.len() - 4).ok()?;
        bytes[..4].copy_from_slice(&size.to_le_bytes());
        Some(Box::into_raw(bytes.into_boxed_slice()).cast())
    })
    .ok()
    .flatten()
    .unwrap_or(ptr::null_mut())
}

/// # Safety
/// ptr must be a live allocation from this module with its original total size.
#[no_mangle]
pub unsafe extern "C" fn cts_free(ptr: *mut u8, total: usize) {
    if !ptr.is_null() {
        drop(Box::from_raw(ptr::slice_from_raw_parts_mut(ptr, total)))
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn rejects_invalid_frames_and_releases_owned_output() {
        unsafe {
            assert!(cts_scan(ptr::null(), 1).is_null());
            assert!(cts_scan([255].as_ptr(), 1).is_null());
            let ptr = cts_scan(b"ok".as_ptr(), 2);
            assert_eq!(slice::from_raw_parts(ptr, 6), b"\x02\0\0\0[]");
            cts_free(ptr, 6);
        }
    }
}
