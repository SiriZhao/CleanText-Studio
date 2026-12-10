import { describe, expect, it } from "vitest";
import { resolveSponsorConfiguration, sponsorConfiguration } from "./sponsors";

describe("sponsor configuration", () => {
  it("shows the configured payment resources and GitHub Star link", () => {
    expect(sponsorConfiguration.repository).toBe("https://github.com/SiriZhao/CleanText-Studio");
    expect(sponsorConfiguration.payment.map(({ id }) => id)).toEqual(["wechat", "alipay"]);
    expect(sponsorConfiguration.payment.every(({ image }) => image.length > 0)).toBe(true);
  });

  it("keeps unconfigured overseas channels hidden", () => {
    expect(sponsorConfiguration.external).toEqual([]);
    expect(resolveSponsorConfiguration({}, {}).payment).toEqual([]);
  });

  it("resolves replacement files and applies each sponsor provider's origin", () => {
    const settings = {
      wechat_pay: "maintainer.png",
      alipay: "../unrelated.jpg",
      github_sponsors: "https://github.com/sponsors/Maintainer",
      ko_fi: "https://example.com/maintainer",
      buy_me_a_coffee: "http://www.buymeacoffee.com/maintainer",
    };
    const resources = { "../../assets/sponsors/maintainer.png": "/maintainer.png" };
    const result = resolveSponsorConfiguration(settings, resources);
    expect(result.payment).toEqual([{ id: "wechat", image: "/maintainer.png" }]);
    expect(result.external).toEqual([{ id: "github_sponsors", url: settings.github_sponsors }]);
  });
});
