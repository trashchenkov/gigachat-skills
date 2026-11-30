# Pi — direct Chat Completions

[Pi model configuration](https://github.com/earendil-works/pi/blob/main/packages/coding-agent/docs/models.md);
[GigaChat release examples](https://github.com/salute-developers/gigachat4#recommended-agent-harnesses).
Use `openai-completions`, not `openai-responses`. Pi reads the value of
`$VARIABLE` from the process environment; never substitute a literal key in a
shared configuration. Keep existing providers when applying a snippet.

To test without changing the default Pi config, start with
`PI_TEST_CONFIG="$(mktemp -d)"` and save the following as
`$PI_TEST_CONFIG/models.json` (AI Studio 708B):

```json
{
  "providers": {
    "gigachat-studio": {
      "api": "openai-completions",
      "apiKey": "$GIGACHAT_AISTUDIO_API_KEY",
      "baseUrl": "https://api.aistudio.giga.chat/v1",
      "models": [
        {
          "id": "GigaChat-4-708B-A41B",
          "name": "GigaChat 4 708B",
          "reasoning": false,
          "contextWindow": 32000,
          "maxTokens": 2048
        }
      ]
    }
  }
}
```

For Cloud.ru use a second provider ID, e.g. `gigachat-cloud`, with
`https://foundation-models.api.cloud.ru/v1`, `$CLOUDRU_API_KEY`, and
`GigaChat/GigaChat-4-708B-A41`. These are provider-specific model IDs; the sample
context and output values are conservative smoke-test settings, not provider
limits.

Use the same Pi version and mode as the documented test before enabling
more tools. Keep MCP and project extensions out of the disposable test
workspace. Example with Pi 1.7.0 and a dedicated agent directory:

```bash
pi --agent-dir "$PI_TEST_CONFIG" -p --mode json --no-session \
  --no-mcp --no-extensions --no-skills --no-context-files \
  --tools read,edit --provider gigachat-studio --model GigaChat-4-708B-A41B \
  -- "Use a file-reading tool to read case-note.txt and report its marker."
```

Read mode can be narrowed to `--tools read`. For an edit, verify the changed
file rather than relying on the model's summary. Do not enable `bash` just to
make a smoke test pass; test that separately if the recipe needs shell access.

Observed 2026-11-30 on both providers with Pi 1.7.0 in JSON mode: file reads, targeted edits, and an independently verified code fix passed. Shell and TUI were not tested.
