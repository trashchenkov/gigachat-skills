# Decision Rules

Identify the provider and authorization first, then the required API contract, then the client library. Keep a working provider and contract unless the user requests a change.

## Confidence

- `smoke-covered`: routing rule has a lightweight verification script where practical
- `source-backed`: routing rule is supported by upstream docs, package metadata, or source
- `inference`: cautious recommendation derived from evidence

## Default routing order

1. Use the existing URL or key issuer to distinguish classic OAuth, AI Studio, Cloud.ru, and a proxy. Ask for the URL or issuer only if it matters and cannot be inferred; do not request a secret.
2. Check whether the exact endpoint and model meet the required contract: Chat Completions, Responses, Messages, or a native API method. An OpenAI SDK import or a model name is not enough.
3. Route ready-made harness provider configuration for hosted AI Studio / Cloud.ru to `gigachat-harnesses`. Route GigaChat-specific Deep Agents profile behavior to `deepagents-gigachat` independently of transport selection.
4. Use `gigachat-compatible-api` for direct application code using HTTP, OpenAI SDK, or LangChain against AI Studio / Cloud.ru. Use `gigachat` or `langchain-gigachat` for classic native workflows. For basic classic v1 integration with an existing OpenAI SDK, check the [documented direct subset](https://developers.sber.ru/docs/ru/gigachat/guides/compatible-openai) and OAuth token handling first.
5. Pick `gpt2giga` only for explicit proxy work or required translation the deployed version supports. If the selected direct API does not support the required contract, explain the gap rather than silently changing the protocol.

## Choose by task shape

### Use `gigachat`

- when the application uses the classic/native contract or already uses the SDK
- when you need explicit control over auth, retries, payloads, files, or function calling
- when you want the clearest debugging path

Status: `smoke-covered`

### Use `langchain-gigachat`

- when the app uses or needs the `langchain-gigachat` adapter for the classic API
- when you need LangChain messages, runnables, tool binding, embeddings, or RAG
- when wrapper-level abstractions matter more than raw SDK control

Status: `smoke-covered`

### Use `deepagents-gigachat`

Choose `deepagents-gigachat` when:

- the app runs through Deep Agents or `deepagents-code`
- the user asks about HarnessProfile, provider profiles, or model profile behavior
- GigaChat-specific Deep Agents prompts, tool descriptions, or middleware matter
- benchmark/profile caveats affect the implementation

Status: `source-backed`

### Use `gpt2giga`

- when the user requests the proxy explicitly
- when the selected direct route lacks a specific client operation, and the proxy supports that operation on its configured upstream
- when keeping an existing client requires protocol translation rather than merely setting a base URL

Status: `smoke-covered`

## File modality rule

Prefer one modality per request until the exact combination has been tested on the selected model/API.

Good:

- image + image
- audio + audio
- document + document

Avoid:

- image + audio
- image + pdf
- audio + pdf

If the task needs multiple modalities, split it into separate requests and combine results in application code.

Status: `smoke-covered`

## Mixed-modality context rule

Do not rely on mixed-modality carryover inside one dialogue.

Historical integration notes recommend splitting modalities. The bundled upload-only scripts do not establish model understanding or prove these limitations. Treat the following as scenarios to validate, not established smoke results:

- single image works
- single audio works
- single PDF works
- multi-image comparison works
- mixed modalities in one request are unreliable
- mixed modalities across turns are unreliable

Status: `smoke-covered`

## Practical routing table

- classic OAuth/native Python integration -> `gigachat-sdk-*`
- classic GigaChat with LangChain -> `langchain-gigachat`
- AI Studio / Cloud.ru Chat Completions, including LangChain -> `gigachat-compatible-api`
- required protocol translation on a supported upstream -> `gpt2giga`
- existing agent harness provider configuration for AI Studio / Cloud.ru -> `gigachat-harnesses`
- GigaChat-specific Deep Agents profile or native adapter setup in Deep Agents -> `deepagents-gigachat`
- native image comparison -> `gigachat-sdk-files-embeddings` or `langchain-gigachat`
- image + audio in one user task -> split into separate requests

Status: `smoke-covered`
