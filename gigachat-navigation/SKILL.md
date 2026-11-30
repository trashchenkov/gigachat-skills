---
name: gigachat-navigation
description: >-
  Chooses a GigaChat integration by endpoint and protocol: classic GigaChat API,
  direct AI Studio or Cloud.ru, or gpt2giga. Use when choosing an API, SDK,
  LangChain adapter, agent harness connection, or Deep Agents profile.
---

# GigaChat Navigation

Use this skill first when the user is unsure which GigaChat integration layer fits the task.

## What this skill covers

- choosing an endpoint and then the smallest integration layer for it
- mapping user intent to the right skill
- understanding smoke-covered capabilities and limitations
- choosing the right implementation skill next

## Workflow

1. Identify the existing `base_url` or where the key was issued (never ask for its value), and the required method/protocol. Do not infer the endpoint from the model name, or silently change the provider or billing account.
2. For an existing harness's provider configuration for AI Studio or Cloud.ru, use `gigachat-harnesses`. For GigaChat-specific Deep Agents profile configuration or behavior, use `deepagents-gigachat` instead.
3. For writing application code calling hosted AI Studio or Cloud.ru over HTTP, the OpenAI SDK, or LangChain, use `gigachat-compatible-api`. Use `ChatOpenAI` if the selected route supports the exact features needed.
4. For classic GigaChat OAuth/native API, use `gigachat-setup` and the native SDK skills, or `langchain-gigachat` for its adapter. Classic v1 also has [documented partial OpenAI SDK compatibility](https://developers.sber.ru/docs/ru/gigachat/guides/compatible-openai).
5. Use `gpt2giga` when a specific client contract needs translation and the deployed proxy version can supply it. Chat Completions does not imply Responses or Anthropic Messages. Keep the user's required protocol.
6. Read the feature matrix for exact evidence scope. For files, upload-only checks do not establish model understanding.

## Read these references as needed

- For routing logic: `references/decision-rules.md`
- For smoke-covered feature coverage: `references/feature-matrix.md`

## Default output

- name the recommended layer explicitly
- state why the other layers are not the default
- point to the next implementation skill or reference file

## Boundaries

- This skill helps choose and navigate.
- It does not replace the implementation skills for SDK chat, files, LangChain, or proxy work.
