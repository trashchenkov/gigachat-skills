# GigaChat Skills

Portable skill folders for AI coding agents that need to write code against the GigaChat API and the GigaChain set of solutions.

This repository is intentionally tool-agnostic. Different agent products expose reusable instructions in different ways:

- some support repository or team-level `skills`
- some rely on project instruction files
- some use custom modes, prompts, or MCP-connected workflows

This repository packages the GigaChat knowledge as self-contained skill folders so it can be adapted to any of those environments.

## What is included

- `gigachat-navigation`
- `gigachat-setup`
- `gigachat-compatible-api`
- `gigachat-harnesses`
- `gigachat-sdk-chat`
- `gigachat-sdk-functions`
- `gigachat-sdk-files-embeddings`
- `langchain-gigachat`
- `gpt2giga`
- `deepagents-gigachat`

Each folder contains:

- `SKILL.md` for trigger logic, workflow, and default behavior
- `references/` for detailed guidance loaded on demand

The repository includes lightweight verification smoke scripts under `verification/` for claims summarized in the feature matrix. It does not include workspace-specific state files or a full benchmark suite; the skill folders remain the reusable instruction layer.

## Skills

### `gigachat-navigation`

Choose the provider and required protocol before choosing an integration layer:

- direct AI Studio or Cloud.ru Foundation Models
- existing agent harnesses using either hosted endpoint
- native `gigachat` SDK
- `langchain-gigachat`
- `gpt2giga`
- `deepagents-gigachat`

Use this first when the agent should decide which path fits the task.

### `gigachat-setup`

Use for classic GigaChat API setup:

- credentials
- OAuth scope selection
- TLS certificates
- environment variables
- connectivity troubleshooting

### `gigachat-compatible-api`

Use for direct AI Studio and Cloud.ru with their own API keys. Start with
Chat Completions over HTTP or the OpenAI SDK, including from LangChain when
applicable. Check the exact operation separately; Chat Completions does not
imply Responses or Anthropic Messages.

### `gigachat-harnesses`

Use to configure an existing agent client for hosted GigaChat 4. Choose by
the client's actual API format and use only a tested direct or gateway route.
See [live harness evidence](verification/LIVE_TESTS.md#2026-11-30--gigachat-4-harnesses)
for versions and task-level results. Special Deep Agents profiles remain in
`deepagents-gigachat`.

### `gigachat-sdk-chat`

Use for direct Python integration with the official `gigachat` SDK:

- chat
- streaming
- message history
- model selection
- token counting

### `gigachat-sdk-functions`

Use for native tool and function calling with the official SDK:

- function schemas
- tool selection
- second-turn tool result flow
- built-in function caveats

### `gigachat-sdk-files-embeddings`

Use for:

- file upload and lifecycle
- file-backed prompts
- multimodal constraints
- direct embeddings

### `langchain-gigachat`

Use for LangChain-based work with GigaChat:

- chat models
- tools
- structured output
- embeddings
- RAG

### `gpt2giga`

Use when the proxy is requested or the required client protocol needs translation supported by the configured proxy and upstream. A direct OpenAI-compatible endpoint does not inherently require a proxy.

### `deepagents-gigachat`

Use when building or configuring Deep Agents / `deepagents-code` with GigaChat harness profiles:

- profile package installation
- provider keys and auto-registration
- `deepagents-code` model config
- profile behavior and benchmark caveats


## Version baseline

Updated 2026-11-16. Stable versions: SDK 0.2.4, langchain-gigachat 0.5.1, GPT2GIGA 0.3.2,
deepagents-gigachat 0.0.4. SDK v2 is available in the stable line; adapter v2 requires the
explicit preview combination documented in its skill. Preview gateway storage also requires
its documented proxy version. June verification records describe their original environment.

## Verification smoke scripts

The `verification/` folder contains lightweight scripts referenced by `gigachat-navigation/references/feature-matrix.md`. They are not a full benchmark suite. By default they avoid live API calls; pass `--live` when credentials or a local `gpt2giga` proxy are configured.

Examples:

```bash
python verification/gigachat_chat.py --live --json
python verification/langchain_chat.py --live --json
python verification/gpt2giga_openai_http.py --live --json
python verification/gigachat_direct_http.py --provider studio --model GigaChat-4-708B-A41B --live --json
```

See `verification/LIVE_TESTS.md` for the latest public-safe live smoke evidence.

## OpenCode verification

For an isolated evaluation, add this repository's absolute path to a task's `opencode.json`
`skills` array. OpenCode may also discover older global copies under `~/.agents/skills` and
`~/.claude/skills`. Check the effective skill path and the session's actual `skill` tool event;
a folder on disk alone does not demonstrate that the agent loaded it.
With a shared OpenCode server, explicitly create the session in the task directory rather
than assuming the CLI working directory becomes the session location.

Task prompts, including direct-provider and classic OAuth routing regressions, are in
[agent_tasks.json](verification/agent_tasks.json);
[opencode_eval.py](verification/opencode_eval.py) checks the actual skill source and tool use.

## How to use this repository

There is no universal installation path across agent products.

Instead, use the repository in the way your agent environment expects reusable instructions to be provided:

1. Copy one or more skill folders into the place where your agent loads project or team skills.
2. If your tool does not support native skill folders, adapt the contents of `SKILL.md` and `references/` into that tool's project instruction mechanism.
3. Keep each skill folder intact so the workflow guidance and references stay together.

## Adapting to different agent tools

Typical patterns across modern coding agents include:

- repository-level instruction files
- reusable skill or module folders
- custom modes with tool selection and long-form instructions
- team-level shared prompts or agent bundles

This repository maps best to tools that support reusable instruction folders directly. For tools that do not, the content is still usable as a structured source of project guidance.

## Confidence labels

The skills use these evidence labels:

- `smoke-covered`: covered by a lightweight script in `verification/`; run with `--live` to reproduce against configured services
- `source-backed`: supported by upstream documentation, release notes, or source code
- `caution`: supported by evidence but unsafe as a default recommendation
- `inference`: useful recommendation, but not a hard guarantee
- `observed`: successful or unsuccessful live observation on a stated route and model, not a provider contract
- `blocked`: no compatibility result because access or billing prevented the check

## Important cross-skill rule

For GigaChat file workflows, prefer one file modality per request until the exact model/API combination is validated. This is a conservative default; upload-only checks do not prove a platform-wide restriction.

Conservative starting points:

- image + image
- audio + audio
- document + document

Validate separately before relying on:

- image + audio
- image + pdf
- audio + pdf

If a user task spans multiple modalities, split the work into separate requests and combine results in application code.

## Notes

- `gpt2giga` is documented as a compatibility layer, not as a byte-for-byte replacement for OpenAI or Anthropic APIs.
- `langchain-gigachat` is for LangChain-native workflows; use the native SDK skills when LangChain is not needed.
- `deepagents-gigachat` is for Deep Agents harness/profile behavior; use it only when Deep Agents or `deepagents-code` is in scope.
- `gigachat-setup` should usually come before implementation-specific skills.
