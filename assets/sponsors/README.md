# Sponsor assets

`config.json` is the source for sponsor links and payment channels used by the React workspace.

- `github_star` is the project repository and stays available as a community support link.
- `wechat_pay` and `alipay` name the corresponding QR image in this directory. Set a channel to `null` to hide it.
- `github_sponsors`, `ko_fi`, and `buy_me_a_coffee` accept an official HTTPS URL or `null`. Unset channels stay hidden.

Replace a QR image only with a resource supplied by the project maintainer. Keep the existing filename or update the matching configuration value. Do not add demonstration QR codes to production resources.
