# Profile Behavior

Use this file to explain what `deepagents-gigachat` changes at runtime.

## Default rule

Treat `deepagents-gigachat` as a model/provider harness profile for Deep Agents. It changes the agent harness around GigaChat; it is not a replacement for the GigaChat API, `langchain-gigachat`, or `gpt2giga`.

Status: `source-backed`

## What the profile changes

Upstream documentation says the profile:

- replaces the default Deep Agents system prompt with a GigaChat-tuned prompt
- rewrites descriptions for file and shell tools such as `ls`, `read_file`, `write_file`, `glob`, `grep`, `edit_file`, and `execute`
- adds `ThinkToolMiddleware` for explicit reasoning-tool steps
- includes shell safety, path normalization, context-window guarding, deterministic-output and
  specification audits, memory-task nudges, and loop breaking in 0.0.4
- supports an optional tool-contract middleware
- registers under provider keys `gigachat` and `giga`

Status: `source-backed`

## Why this matters

Deep Agents performance depends on more than the chat model call. The profile aligns the harness prompt, tool descriptions, and middleware with GigaChat tool-calling behavior. This is why Deep Agents + GigaChat should not be treated as just another `GigaChat(...)` constructor example.

Status: `source-backed`

## Provider keys

Use model specs such as:

```text
gigachat:GigaChat-3-Ultra
gigachat:GigaChat-2-Max
giga:GigaChat-3-Ultra
```

The `giga` key is a compatibility alias. Prefer `gigachat` in new examples unless an existing environment already uses `giga`.

Status: `source-backed`

## Discovery and debugging

Normal path:

1. Install `deepagents-gigachat`.
2. Start Deep Agents in the same environment.
3. Select or configure a `gigachat:*` model.
4. Let entry-point discovery load the profile.

If the profile appears absent:

- verify package installation in the active environment
- verify the provider key in the model spec is `gigachat` or `giga`
- check whether the model wrapper reports provider metadata that allows Deep Agents to match the profile
- avoid copying profile internals into app code unless debugging a discovery bug

Status: `source-backed`

## Backend/path caveat

For published profile **0.0.4** (baseline 2026-11-16), use a local filesystem backend with
`virtual_mode=True`, explicitly selected. The prompt expects relative paths such as `notes.md`
and `src/main.py`, not host absolute paths. `PathNormalizerMiddleware` normalizes file-tool results.
The shell still runs in the host workspace; `/notes.md` in a virtual file tool is not a host-shell path.
A virtual filesystem does not sandbox arbitrary shell commands. Older profile guidance using
`virtual_mode=False` described earlier releases and must not be applied to 0.0.4.

Sources: [published 0.0.4 README](https://pypi.org/project/deepagents-gigachat/0.0.4/),
[profile source](https://github.com/ai-forever/deepagents-gigachat).

Status: `source-backed caution`
