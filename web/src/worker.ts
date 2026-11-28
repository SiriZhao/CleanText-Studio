import { handleConversion, type ConversionRequest } from "./conversion";

self.onmessage = async (event: MessageEvent<ConversionRequest>) => {
  const response = await handleConversion(event.data);
  self.postMessage(response);
};
