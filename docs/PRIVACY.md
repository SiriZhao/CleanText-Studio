# Privacy

CleanText Studio does not require an account. The default text-cleaning and
document-conversion workflows process content locally and do not use
advertising or telemetry. The application does not automatically read the
clipboard or scan the filesystem; files are opened when the user selects them.
Logs do not intentionally record the full document text.

The static Web workspace processes selected files in the browser and does not
upload them as part of cleanup or conversion. It has no AI refinement feature.
Using the hosted site still requires requesting the site from its hosting
provider.

Desktop AI refinement is optional. After the user selects text and confirms a
request, that text is sent to the configured third-party API. Provider
retention and processing follow its policies. API keys are stored in the
operating-system credential store where supported, or kept only for the
session; they are not written to ordinary application settings.

Read [AI privacy](AI_PRIVACY.md) and [API configuration](API_CONFIGURATION.md)
for request and credential details.
