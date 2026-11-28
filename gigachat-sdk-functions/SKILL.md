---
name: gigachat-sdk-functions
description: >-
  Uses function calling with the official GigaChat Python SDK: custom functions,
  built-in functions like text2image, function_call modes, response parsing, and
  returning tool results back to the model. Use when building agents or tool-use
  flows directly on top of gigachat.
---

# GigaChat SDK Functions

Use this skill for native GigaChat tool calling with the official SDK.

## What this skill covers

- `functions` schema design
- `function_call` modes
- handling `finish_reason == "function_call"`
- returning v2 `tool` / `function_result` parts or retained v1 `function` messages
- built-in functions such as `text2image`
- function schema validation

## Workflow

1. Read `references/function-calling.md` and choose the installed SDK/API contract. Stable SDK `0.2.4` supports v2 and retained v1.
2. For new v2 code use `tools` and structured content; for retained v1 use `functions` and `Chat`.
3. Use the selection option of that contract; do not mix LangChain `tool_choice` with native `tool_config`.
4. If the model returns a function call, execute the tool in your code.
5. Append assistant function-call output and the function result message, then call the model again.
6. Validate broken schemas before blaming the model.
7. Prefer the smallest complete two-step tool loop that satisfies the task.

## Read these references as needed

- For custom and built-in function patterns: `references/function-calling.md`

## Default output

- include the full two-step tool loop, not only the first model call
- avoid complex schema constructs as the default
- state explicitly when a built-in returns file references rather than inline bytes

## Boundaries

- Do not cover LangChain tool wrappers here; use `langchain-gigachat`.
- For direct AI Studio / Cloud.ru `tools` and `tool_calls`, use `gigachat-compatible-api`. Use `gpt2giga` for proxy-specific translation.
