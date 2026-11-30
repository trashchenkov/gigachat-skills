# DeepSeek Harness — direct Chat Completions

Use the independent `dsh` client, not a DeepSeek model ID or account.
The [GigaChat release example](https://github.com/salute-developers/gigachat4#deepseek-harness)
uses `@deepseek-ai/dsh@0.2.2-rc.5` and the `llm-pi-ai` provider plugin.
Keep the launcher version explicit; plugin names and CLI options can change.

Minimal patch for AI Studio (`gigachat-dsh.yml`):

```yaml
- id: llm-pi-ai
  config:
    providers:
      gigachat-studio:
        api: openai-completions
        baseURL: https://api.aistudio.giga.chat/v1
        apiKeyEnv: GIGACHAT_AISTUDIO_API_KEY
        retryPolicy:
          mode: normal
          maxRetries: 0
        models:
          - id: GigaChat-4-708B-A41B
            maxTokens: 4096
            contextWindow: 131072

- id: agent-default-model
  config:
    provider: gigachat-studio
    model: GigaChat-4-708B-A41B
```

For Cloud.ru change the provider name in both places, use the Foundation
Models base URL and `CLOUDRU_API_KEY`, and set
`GigaChat/GigaChat-4-708B-A41` in both model fields. Pass the patch for the
current invocation rather than overwriting the default model.

The context and output numbers are bounded fixture settings, not provider
maximums. For the [headless CLI](https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/bundle/headless/README.md),
use the following in a disposable workspace with a synthetic `case-note.txt`:

```bash
printf '%s\n' 'Read case-note.txt using the read tool and report its marker.' |
  dsh --profile headless --patch ./gigachat-dsh.yml --json \
    --permission-mode workspace-write --approval-policy never -
```

Keep permissions scoped to the disposable workspace; `never` denies requests
for approval instead of prompting. Verify actual tool output, not just a
completed tool event. On 2026-11-30 both 708B hosted routes passed read, edit,
and a fix with the local test command in DeepSeek Harness 0.2.2-rc.5 headless.
The fix was tested in a Linux workspace where the client's shell sandbox
could run normally. Do not assume TUI support from a headless test.
