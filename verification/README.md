# Verification smoke scripts

This folder contains opt-in live smoke scripts and the independent OpenCode evaluation runner.
Run `python -m unittest discover -s tests` for offline regressions; use Python 3.12+ for current evaluation examples.

The smoke scripts are referenced by
`gigachat-navigation/references/feature-matrix.md`.

They are **smoke checks**, not a full benchmark suite. By default scripts do
not call external services. Pass `--live` to run real checks against GigaChat or
a local `gpt2giga` proxy or a direct AI Studio / Cloud.ru endpoint.

## Common environment

Native SDK / LangChain checks need one of:

- `GIGACHAT_CREDENTIALS`
- `GIGACHAT_USER` + `GIGACHAT_PASSWORD`
- an already-supported SDK token/auth environment

Proxy checks use:

- `GPT2GIGA_BASE_URL` (default: `http://127.0.0.1:8090/v1`)
- `GPT2GIGA_API_KEY` or `OPENAI_API_KEY` (default test key for local dev)

Direct Chat Completions checks use:

- `GIGACHAT_AISTUDIO_API_KEY` for `--provider studio`
- `CLOUDRU_API_KEY` for `--provider cloud`
- An explicit `--model` copied from that provider's catalog

The stdlib-only direct script checks text, a complete structured tool roundtrip,
and text SSE. It reports HTTP/auth/access errors separately from malformed or
semantically invalid results; it does not log credentials or raw results.

## Examples

```bash
python verification/gigachat_chat.py --live --json
python verification/langchain_chat.py --live --json
python verification/gpt2giga_openai_http.py --live --json
python verification/gigachat_direct_http.py --provider studio --model GigaChat-4-708B-A41B --live --json
python verification/gigachat_direct_http.py --provider cloud --model GigaChat/GigaChat-4-708B-A41 --live --json
python verification/gigachat_file_context_single.py --live --file-kind image --json
python verification/gigachat_file_context_single.py --live --file-kind audio --json
python verification/gigachat_file_context_single.py --live --file-kind pdf --json
```

A missing dependency, missing credentials, or stopped proxy returns `SKIP` with
a reason and exit code `0`. A failed live behavior check returns `FAIL` and exit
code `1`.

## Harness fixture checks

`harness_cases.py` prepares clean, synthetic read, edit, or bug-fix workspaces.
Use the chosen client's own tool/stream events as well as the fixture artifact
check. Run the public and independent Python tests without provider credentials
or network access, in an isolated read-only workspace after the agent exits.
Read or patch success alone does not establish shell execution. Report exact
harness version, mode, upstream provider/model, and direct or gateway route
alongside each result in [LIVE_TESTS.md](LIVE_TESTS.md).

## Reproducible environments

Use separate environments for stable and preview adapters; do not update a running project's
lock file just to run these checks. As of 2026-11-16 the baselines are SDK `0.2.4`, stable
adapter `0.5.1`, proxy `0.3.2`, and profile `0.0.4`. Preview adapter v2 requires `0.5.3a1`
with SDK `0.3.0a1`; gateway storage requires proxy `0.3.3a1`.

A `skip` is not a successful API check. Record package versions, model name, API route,
assertions actually executed, and skipped scenarios alongside a result. The legacy file-context
scripts upload fixtures only. For independent OpenCode code-generation tasks, use
[agent_tasks.json](agent_tasks.json) with [opencode_eval.py](opencode_eval.py).
The runner checks actual skill/reference loading; review and execute the generated program
separately to verify API behavior. Keep local transcripts and run results outside this repository.
