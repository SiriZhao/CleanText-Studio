import configuration from "../../assets/sponsors/config.json";

const repository = "https://github.com/SiriZhao/CleanText-Studio";
const qrResources = import.meta.glob<string>("../../assets/sponsors/*.{png,jpg,jpeg,webp}", {
  eager: true,
  import: "default",
  query: "?url",
});
const qrDirectory = "../../assets/sponsors/";

const paymentKeys = [["wechat", "wechat_pay"], ["alipay", "alipay"]] as const;
const linkKeys = [
  ["github_sponsors", ["github.com"], "/sponsors/"],
  ["ko_fi", ["ko-fi.com"], "/"],
  ["buy_me_a_coffee", ["buymeacoffee.com", "www.buymeacoffee.com"], "/"],
] as const;

export function resolveSponsorConfiguration(
  settings: Record<string, unknown>,
  resources: Record<string, string>,
) {
  const payment = paymentKeys.flatMap(([id, key]) => {
    const file = settings[key];
    if (typeof file !== "string" || !/^[a-zA-Z0-9_-]+\.(?:png|jpe?g|webp)$/.test(file)) return [];
    const image = resources[qrDirectory + file];
    return image ? [{ id, image }] : [];
  });
  const external = linkKeys.flatMap(([id, hosts, prefix]) => {
    if (typeof settings[id] !== "string") return [];
    try {
      const url = new URL(settings[id]);
      if (url.protocol === "https:" && (hosts as readonly string[]).includes(url.hostname) &&
        !url.port && !url.username && !url.password && url.pathname.startsWith(prefix) && url.pathname.length > prefix.length) {
        return [{ id, url: url.href }];
      }
    } catch {
      // Invalid optional channels do not appear.
    }
    return [];
  });
  return { repository, payment, external };
}

export const sponsorConfiguration = resolveSponsorConfiguration(configuration, qrResources);
