---
name: gigachat-harnesses
description: >-
  Configure an existing agent harness to use GigaChat 4 via AI Studio or
  Cloud.ru. Use for Pi, DeepSeek Harness, OpenCode, Deep Agents Code, Codex CLI,
  or Claude Code provider setup and end-to-end tool troubleshooting. Not for
  writing raw API clients, classic OAuth setup, or custom Deep Agents profiles.
---

# GigaChat in agent harnesses

1. Identify the harness, exact version, provider, and required API format. Keep
   the user's provider and billing account. A model that answers an HTTP test
   is not automatically compatible with a harness.
2. Use the provider's own API key and exact served model ID from
   `gigachat-compatible-api`. Use a named provider or a temporary config; put
   only environment variable references in examples. Preserve existing
   defaults, auth, and permissions.
3. Use Chat Completions directly if the harness supports it. Codex CLI needs
   Responses; Claude Code on the Anthropic-compatible route needs Messages
   and its streaming events. If the provider lacks the required protocol, use
   only a verified existing gateway that targets the intended upstream. Do not
   assume `gpt2giga` can take a hosted API as its upstream.
4. Validate in a disposable workspace: the harness must read a file through a
   tool, make an actual targeted edit, and fix a small task whose tests are
   independently checked. If claiming shell behavior, verify the client
   actually executed the local test command, not merely that the final patch
   passes. Keep the tested harness version, mode, model, and provider in scope.

Check the [compatibility matrix](references/compatibility.md) before choosing a route.
Select the client reference: [Pi](references/pi.md),
[DeepSeek Harness](references/deepseek-harness.md),
[OpenCode](references/opencode.md),
[Deep Agents Code](references/deep-agents-code.md),
[Codex CLI](references/codex.md), or
[Claude Code](references/claude-code.md).
For the verified AI Studio and Cloud.ru Responses/Messages bridge, use [LiteLLM](references/litellm.md).
