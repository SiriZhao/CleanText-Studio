# AI privacy

Text cleanup, document preview, and format conversion run locally. These
workflows do not send document content to an AI model or conversion service.

AI refinement is an optional desktop feature. It contacts a third-party API
only after the user configures a provider, selects text, reviews the request
details, and confirms sending. The provider receives the selected text included
in that request. Its retention and processing are governed by its own terms and
privacy policy. Do not submit material that must not be processed by that
provider.

The application does not intentionally include local full file paths, user or
device names, recent-file lists, Word metadata, logs, or the API key in the
request content. Sensitive-information scanning is best-effort and may miss
content. Redaction mappings are kept in memory.

API keys are stored in the operating system credential store where supported,
or can be kept only in the current session. Keys are not written to ordinary
settings JSON or included in exported configuration. See
[API configuration](API_CONFIGURATION.md) for endpoint and transport rules.
