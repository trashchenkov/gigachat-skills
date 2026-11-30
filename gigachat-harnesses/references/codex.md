# Codex CLI — AI Studio and Cloud.ru via LiteLLM

Codex custom providers use `wire_api = "responses"`. Direct
`POST /v1/responses` returned 404 on both hosted GigaChat providers on
2026-11-30. A Chat Completions base URL alone does not work.

**Verified:** Codex CLI 0.172.0 and LiteLLM 1.111.1 with hosted GigaChat 4
708B in AI Studio and Cloud.ru, in headless mode. Codex read a file, made a targeted
edit with the built-in `apply_patch`, fixed a code defect, ran the local
tests via `exec_command`, and sent tool results back with their call IDs. The fixture tests passed
independently. This is a file/shell workflow, not a claim about every Codex capability.

## Isolated setup

Start the [gateway for your provider](litellm.md). Create a separate Codex
home for a smoke test. From the skill folder, generate the catalog for the installed
Codex version:

```bash
TEST_CODEX_HOME="$(mktemp -d)"
python3 scripts/codex_aistudio_catalog.py > "$TEST_CODEX_HOME/catalog.json"
```

For Cloud.ru pass `--provider cloudru` to the Python script and replace
`gigachat4-studio` below with `gigachat4-cloud`.

Save the following as `$TEST_CODEX_HOME/config.toml`. Replace the catalog
placeholder with its absolute path; set `LITELLM_CLIENT_KEY` in the process
environment to a gateway key, **not** the upstream provider key.

```toml
model = "gigachat4-studio"
model_provider = "litellm_local"
model_catalog_json = "/absolute/path/to/catalog.json"
web_search = "disabled"

[shell_environment_policy]
inherit = "none"
set = { PATH = "/usr/local/bin:/opt/homebrew/bin:/usr/bin:/bin" }

[model_providers.litellm_local]
name = "Local LiteLLM"
base_url = "http://127.0.0.1:4000/v1"
env_key = "LITELLM_CLIENT_KEY"
wire_api = "responses"
request_max_retries = 0
stream_max_retries = 0
```

Example headless invocation from a disposable workspace with a synthetic
`case-note.txt`, using Codex's normal workspace-write sandbox:

```bash
CODEX_HOME="$TEST_CODEX_HOME" codex exec --sandbox workspace-write \
  --skip-git-repo-check --ephemeral --json -- \
  'Use the file-reading tool to read case-note.txt and report its marker.'
```

The catalog keeps the installed entries and selects direct tool mode with
`exec_command` and free-form `apply_patch`. It does not advertise web search
or image input. The context size is a smoke-test setting, not the provider's
maximum.

If execution fails, check the returned tool result and not just the SSE
tool call or successful HTTP status. In the first test an external macOS
Seatbelt policy plus Codex's nested native sandbox blocked the command even
with a known-good local Responses fixture. The same fixture and gateway
passed with a single effective sandbox. Do not disable a sandbox or grant
new host permissions just to reproduce the test.

References: [Codex configuration](https://learn.chatgpt.com/docs/config-file/config-reference),
[LiteLLM Codex catalog setup](https://docs.litellm.ai/docs/proxy/client_setup/codex_cli#model-metadata-for-custom-aliases).
