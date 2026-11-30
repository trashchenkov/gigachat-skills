# Hosted GigaChat 4 compatibility

The unit of evidence is a harness version and mode, GigaChat 4 model ID,
provider, and route. Read, edit, and fix are separate tests; shell is an
additional claim. These results are for 708B only, not for 37B or other routes.

| Harness and mode | AI Studio | Cloud.ru |
|---|---|---|
| Pi 1.7.0, noninteractive JSON | Direct Chat Completions: read, edit, fix passed | Direct Chat Completions: read, edit, fix passed |
| DeepSeek Harness 0.2.2-rc.5, headless | Direct Chat Completions: read, edit, fix + scoped test command passed | Direct Chat Completions: read, edit, fix + scoped test command passed |
| OpenCode 2.0.20, headless | Direct Chat Completions: read, edit, fix + scoped test command passed | Same, after an initial filtered read turn |
| Deep Agents Code 0.2.16, headless | Chat Completions: read, edit, fix + scoped test command passed | Chat Completions: read, edit, fix + scoped test command passed |
| Codex CLI 0.172.0, Responses route | Direct 404; LiteLLM 1.111.1: read, edit, fix + scoped shell command passed with the direct-tool catalog | Direct 404; LiteLLM 1.111.1: read, edit, fix + scoped shell command passed |
| Claude Code 2.1.322, headless Anthropic Messages | Direct Messages 404; LiteLLM 1.111.1: read, edit, fix + scoped shell command passed | LiteLLM 1.111.1: read, edit, fix + scoped shell command passed. Direct Messages also passed experimentally; not in the Cloud.ru API spec |

Protocol probes are dated 2026-11-30; HTTP success or SSE without a client task
is not a verified harness integration. A route missing from a provider's spec is
experimental even if it works in a specific run. For exact checks, versions,
and failures see [live test evidence](https://github.com/trashchenkov/gigachat-skills/blob/main/verification/LIVE_TESTS.md#2026-11-30--gigachat-4-harnesses).
