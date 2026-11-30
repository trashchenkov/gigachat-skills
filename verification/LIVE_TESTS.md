# Live Smoke Evidence

This file records public-safe live smoke evidence for the scripts and provider checks in
this repository. Do not include credentials, tokens, local secret paths, or raw
request/response payloads here.

## 2026-11-30 — GigaChat 4 harnesses

Fresh direct protocol probes: both 708B hosts returned HTTP 404 for Responses
(`POST /v1/responses`). Streaming `POST /v1/messages?beta=true` returned 404
on AI Studio and 200/SSE on Cloud.ru, including `message_start`, content-block
events, `message_delta`, and `message_stop`. These probes are independent of
the client tests; Cloud.ru does not document the route in its public API spec.

### Pi 1.7.0 (noninteractive JSON)

| Provider / route | Request model | Read + stream | Edit | Bug fix |
|---|---|---|---|---|
| AI Studio / direct Chat Completions | `GigaChat-4-708B-A41B` | pass | pass | pass |
| Cloud.ru / direct Chat Completions | `GigaChat/GigaChat-4-708B-A41` | pass | pass | pass |

Each case used a fresh synthetic workspace from `harness_cases.py` and native
Pi tool events. The read case reproduced a marker not present in the prompt.
The edit changed only the requested JSON value. The bug fix changed only
`totals.py`, with the original public test failing before the edit and both
public and independent tests passing afterward. The independent test process ran
without provider credentials, in a read-only container with networking disabled.
The Pi session was deliberately limited to file tools; shell and TUI were not tested.

### DeepSeek Harness 0.2.2-rc.5, headless

Both 708B hosted APIs passed actual file read, exact edit, and a code fix
through Chat Completions SSE. Bash executed the local unittest command with
two passing tests, and the tool result reached the model. Before the edit
the fixture reproduced the bug; afterward public and independent tests
passed, with no unrelated edits. Nested macOS sandboxing and Docker Desktop
host bind mounts prevented shell execution in earlier test environments;
a Linux guest-local workspace fixed those issues without bypassing the
client's workspace-write policy. No TUI claim is made.

### OpenCode 2.0.20 (standalone headless JSON)

Both 708B hosts passed read + streaming, targeted edit, and the bug fix via
direct Chat Completions. The expected public test failed before repair. In each
successful fix run, the actual shell event completed `python3 -B -m unittest -q`
with two tests and `OK`; a separate verifier passed the public and independent
suites and found no unrelated file changes. Shell access was restricted to
the test command in a credential-free, read-only container with no network.
On Cloud.ru the initial read returned HTTP 200 with `response_filter` after
the tool call; a fresh read replay passed.

### Deep Agents Code 0.2.16, headless

With the standard OpenAI provider, `deepagents` 0.7.43, `langchain-openai` 1.8.5
and `use_responses_api=false`, both 708B hosts passed read + SSE, a precise
edit, and a code fix. The actual `execute` result reported two passing tests
and was fed back to the model before the final streamed answer. Separate
credential-free, offline tests passed. The test transport kept the real
credentials outside the agent container and preserved Chat Completions JSON/SSE;
it did not translate the protocol. Early Studio turns hit 429; paced runs passed.

### Codex CLI 0.172.0 with LiteLLM 1.111.1

The first Codex run did not prove agentic compatibility: the raw Responses
function test passed and Codex received structured calls, but no local command
completed. A follow-up used the same deterministic Responses fixture under
two policies. With nested macOS Seatbelt policies the next request contained
the matching tool result but its output was `sandbox_apply: Operation not
permitted`. With one effective sandbox the same control returned the marker.

With a catalog entry for the exact alias and one effective sandbox,
Codex and LiteLLM passed AI Studio 708B read, exact edit, and code fix.
The published gateway configuration and direct-tool catalog were used
for a repeat of all three tasks with native `apply_patch` enabled. The
trace linked `exec_command` and `apply_patch` to their respective results
through matching IDs, and Codex reported actual command and file-change
events. The public test failed on the original fixture; the agent ran it
after the repair, and both public and independent suites passed.
With `drop_params=false`, a shell-only read/roundtrip control also passed;
only `drop_params=true` was exercised for all three AI Studio tasks.
Non-file/shell Codex features were not verified.

### Claude Code 2.1.322, headless

Cloud.ru 708B completed read + SSE, a targeted config edit, and the code fix.
The initial edit used Claude Code's protected `settings.json` filename and
was denied locally. The otherwise equivalent `polling.json` case passed with
a narrowly permitted patch. The fix executed the exact test command, and
independent public and hidden tests ran successfully; only `totals.py` changed.
The isolated test used an authentication-only relay with unchanged Anthropic
Messages and SSE; this route is not in Cloud.ru's public spec.

On AI Studio 708B, direct streaming Messages returned 404. Via LiteLLM
1.111.1 translating Messages to Chat Completions, Claude Code passed the
read, exact edit, and fix. Claude emitted a successful Bash event for
`python3 -B -m unittest -q`, and the streamed next request carried tool
results back. The public test failed before the fix, and the public and
independent suites both passed afterward. The test-only loopback observer
separated credentials; it did not translate protocol or change tool bodies.

### Cloud.ru via LiteLLM 1.111.1 (Codex and Claude Code)

The Cloud.ru gateway used alias `gigachat4-cloud` and upstream
`GigaChat/GigaChat-4-708B-A41`. Codex CLI 0.172.0 (Responses) and Claude Code
2.1.322 (Messages) both completed streamed read, edit, and fix tasks. Codex
used native `apply_patch` and `exec_command` and returned results with matching
tool-call IDs. Claude used Read/Edit for the edit and the exact permitted
Bash test command after the fix. An unapproved shell action was blocked;
the allowed test command succeeded. The original fixtures failed before
repair, and the public and independent suites passed afterward.

Separately, a network-disabled transport probe of the same LiteLLM adapter
observed both protocols translating to `POST /v1/chat/completions`. The
gateway does not rely on the experimental direct Cloud.ru Messages route.
TUI and hosted client tools were not tested.

## 2026-11-28 — GigaChat 4 direct Chat Completions

`verification/gigachat_direct_http.py` passed against both direct providers with
normal TLS verification and provider-specific keys. It checked a plain text
response, a named structured tool call with its result returned to the model
and used in the final answer, and text SSE through `[DONE]`.

| Provider | Request model | Result |
|---|---|---|
| AI Studio | `GigaChat-4-708B-A41B` | text, tool roundtrip, text SSE passed |
| Cloud.ru | `GigaChat/GigaChat-4-708B-A41` | text, tool roundtrip, text SSE passed |

This run did not cover 37B, tool-call streaming, Responses, or Anthropic Messages.
See the provider references for separate dated observations.

## 2026-11-28 — AI Studio direct text embeddings

`GET /v1/models` returned eight chat entries and no embedding entry.
`POST /v1/embeddings` with two different short inputs returned HTTP 200 and
two distinct finite numeric vectors per model: `Embeddings` (1024),
`GigaEmbeddings-3B-2025-09` (2048), and `EmbeddingsGigaR` (2560).
`Embeddings-2` returned `403 model_forbidden` with the key used. OpenAI Python
SDK 3.51.0 returned both 2048-dimensional vectors for
`GigaEmbeddings-3B-2025-09` with the default encoding and with explicit
`encoding_format="float"`. Neither retrieval quality nor Cloud.ru was checked.

## 2026-06-16

Environment shape:

- GigaChat credentials and settings were loaded from local `GIGACHAT_*` environment variables.
- `gigachat==0.2.1`, `langchain-gigachat==0.5.1`, and `deepagents-gigachat==0.0.2` were checked in a disposable virtual environment.
- `gpt2giga` proxy checks used a temporary local proxy on `127.0.0.1` and the same public smoke scripts.
- No secrets or local env-file paths are required to reproduce the command shapes below.

Native SDK / LangChain live results:

| Script | Result |
|---|---|
| `verification/gigachat_chat.py --live --json` | pass |
| `verification/gigachat_stream.py --live --json` | pass |
| `verification/gigachat_embeddings.py --live --json` | pass, vector dimension `2560` |
| `verification/gigachat_functions.py --live --json` | pass, tool call returned |
| `verification/langchain_chat.py --live --json` | pass |
| `verification/langchain_stream.py --live --json` | pass |
| `verification/langchain_embeddings.py --live --json` | pass, vector dimension `2560` |
| `verification/langchain_tools.py --live --json` | pass, tool call returned |
| `verification/langchain_structured_output.py --live --json` | pass |
| `verification/gigachat_files.py --live --json` | pass, file ID returned |
| `verification/gigachat_file_context_single.py --live --file-kind image --json` | pass, file ID returned |

`gpt2giga` live results:

| Script | Result |
|---|---|
| `verification/gpt2giga_openai_http.py --live --json` | pass |
| `verification/gpt2giga_anthropic_http.py --live --json` | pass |
| `verification/gpt2giga_embeddings_http.py --live --json` | pass |
| `verification/gpt2giga_tools_http.py --live --json` | pass, tool call returned |

Notes:

- One alternate local proxy configuration returned an upstream `404 No such model` for embeddings while chat/tool routes worked. A second proxy run using the same environment shape as the successful native embeddings run passed embeddings. Treat embeddings failures as potentially model/account/config-specific before changing skill guidance.
- File-context smoke scripts currently verify upload/file-ID prerequisites, not full semantic understanding of file contents.
