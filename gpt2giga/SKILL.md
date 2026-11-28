---
name: gpt2giga
description: >-
  Runs and configures gpt2giga when a client needs protocol translation to
  GigaChat, or the proxy is requested explicitly. Direct AI Studio / Cloud.ru
  Chat Completions generally do not need this proxy.
---

# gpt2giga

Use this skill for an explicit proxy deployment or when the required operation
needs translation supported by this proxy version and upstream. An OpenAI SDK
alone does not require a proxy. For direct AI Studio or Cloud.ru, start with
`gigachat-compatible-api`; do not assume those hosts are gpt2giga upstreams.

## What this skill covers

- local or Docker startup
- `.env` and CLI configuration
- OpenAI-compatible and Anthropic-compatible endpoints
- proxy auth and pass-through auth
- streaming and model routing behavior
- production hardening

## Workflow

1. Decide whether the user wants local development, Docker, or production deployment.
2. Configure proxy auth separately from GigaChat auth.
3. Select the installed proxy version and GigaChat API route; then point the client SDK at it. Read `references/compatibility.md` before writing Responses history or branching code.
4. If the client should carry its own GigaChat credentials, use pass-token mode.
5. In production, enable proxy API-key auth and avoid DEV-only endpoints.
6. When behavior differs from native OpenAI or Anthropic APIs, explain the mapping rather than hiding it.
7. Prefer the smallest compatibility setup that preserves the client API the user already has.

## Read these references as needed

- For env vars, ports, auth, and startup: `references/config.md`
- For endpoint compatibility and client behavior: `references/compatibility.md`

## Default output

- treat `gpt2giga` as a compatibility layer, not as the default for new native apps
- state which API family is being preserved: OpenAI or Anthropic
- call out that outer orchestration still owns full multi-step tool execution

## Boundaries

- Do not teach raw SDK usage here; use `gigachat-sdk-*`.
