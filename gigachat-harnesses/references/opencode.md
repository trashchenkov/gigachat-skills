# OpenCode — direct Chat Completions

Use the compatible provider package, not OpenCode's Responses-backed OpenAI
provider. OpenCode 2.0.20 uses the `providers`/provider-package config below.
For a different version check the [OpenCode provider docs](https://opencode.ai/docs/providers/).

Minimal project-local `opencode.json` provider entry for AI Studio:

```json
{
  "$schema": "https://opencode.ai/config.json",
  "providers": {
    "gigachat-studio": {
      "package": "@opencode/ai/providers/openai-compatible",
      "settings": {
        "baseURL": "https://api.aistudio.giga.chat/v1",
        "apiKey": "{env:GIGACHAT_AISTUDIO_API_KEY}"
      },
      "models": {
        "giga4": {
          "modelID": "GigaChat-4-708B-A41B",
          "capabilities": {"tools": true}
        }
      }
    }
  }
}
```

For Cloud.ru use a distinct provider ID, its Foundation Models base URL and
`{env:CLOUDRU_API_KEY}`, and set upstream `modelID` to
`GigaChat/GigaChat-4-708B-A41`. The local alias `giga4` is separate from
the ID sent on the wire.

A bounded disposable-workspace check uses
`opencode run --standalone --format json -m gigachat-studio/giga4`.
Keep project permissions scoped to the fixture and inspect completed tool
events, actual file changes, and the final process exit. A message filtered
after a tool call is not a clean end-to-end pass, even if the tool executed.

Observed 2026-11-30 with OpenCode 2.0.20 headless: both 708B hosted routes
passed the read, edit, and bug-fix scenarios, including the exact scoped local
test command. The initial Cloud.ru read reached the provider but ended with
`response_filter` on HTTP 200; a clean retry passed. Do not count the initial
filtered turn as a pass or treat it as an HTTP connection failure.
