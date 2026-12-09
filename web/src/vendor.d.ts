declare const __BUILD_ID__: string;
declare const __APP_VERSION__: string;

declare module "turndown-plugin-gfm" {
  import TurndownService = require("turndown");
  export const gfm: (service: TurndownService) => void;
}
