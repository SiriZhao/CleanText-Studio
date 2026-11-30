# API configuration

AI refinement is optional and available in the desktop application. In
Settings, add a provider configuration with a name, endpoint, model, and your
own API key. Supported options include OpenAI, DeepSeek, Anthropic, compatible
OpenAI-style endpoints, and compatible local endpoints. Model names can be
entered manually; a remote model list is not required.

The application supplies default endpoints and suggested models for known
providers. Custom endpoints are retained and can be reset to their defaults.
Model discovery is optional; if it fails, manual entry remains available.

Where supported, API keys are stored in the operating system credential
manager. Session-only storage is also available. Settings JSON and exported
configuration do not contain the key.

Non-local endpoints must use HTTPS. Plain HTTP is allowed only for localhost,
127.0.0.1, or `::1`. A connection test can make a billable API request; check
the provider's usage and pricing before testing.

AI requests are initiated separately from local cleanup. Review the request
text and notices before confirming. See [AI privacy](AI_PRIVACY.md).
