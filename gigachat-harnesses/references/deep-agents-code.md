# Deep Agents Code — direct Chat Completions, no special profile

This uses the built-in OpenAI-compatible LangChain provider of the `dcode`
CLI. It does not install or select `deepagents-gigachat`. For the native
GigaChat adapter or provider-specific profile behavior, use the separate
`deepagents-gigachat` skill.

In an isolated Deep Agents Code configuration, add the hosted endpoint. See
[compatible APIs](https://docs.langchain.com/oss/deepagents/code/config-file#compatible-apis).
Always set `use_responses_api = false` for this route.

```toml
[models.providers.openai]
base_url = "https://api.aistudio.giga.chat/v1"
api_key_env = "GIGACHAT_AISTUDIO_API_KEY"
models = ["GigaChat-4-708B-A41B"]

[models.providers.openai.params]
use_responses_api = false
max_tokens = 2400

[models.providers.openai.profile]
tool_calling = true
```

For Cloud.ru use its Foundation Models base URL, `CLOUDRU_API_KEY`, and
`GigaChat/GigaChat-4-708B-A41`. The `profile` table above sets a capability flag
in the CLI; it is **not** a GigaChat HarnessProfile extension. Do not overwrite
an existing OpenAI configuration just for the check.

For the minimal file-tool test, choose the exact model and allow only the
fixture's tools, e.g. `dcode --no-tracing --no-mcp --no-interpreter
--allow-fs-tools read_file,edit_file -M openai:GigaChat-4-708B-A41B
-n '<synthetic local task>'`. Run from an isolated test workspace with default
shell permissions left unchanged. Verify the task from tool events and file
contents. See the compatibility matrix before labeling a run complete.

Observed on 2026-11-30 with Deep Agents Code 0.2.16,
`deepagents` 0.7.43 and `langchain-openai` 1.8.5 in headless mode: both hosted
708B models passed read, edit, and the code fix. The scoped shell check also
passed. In the test, an HTTP transport relayed credentials separately without
translating requests or events; production use does not require such a relay.
