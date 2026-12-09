import { checkAssertions } from "./assertion-rules";

self.onmessage = (event: MessageEvent<{ text: string; rules: string }>) => {
  self.postMessage(checkAssertions(event.data.text, event.data.rules));
};
