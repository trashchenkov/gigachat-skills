---
name: gigachat-setup
description: >-
  Sets up the classic GigaChat API: authorization key, OAuth scope, TLS, SDK
  environment variables, and connectivity. For a direct AI Studio or Cloud.ru
  API key, use gigachat-compatible-api instead.
---

# GigaChat Setup

Use this skill for classic GigaChat authorization. First identify the endpoint or key issuer:
- For AI Studio or Cloud.ru API keys, use `gigachat-compatible-api`; do not apply the OAuth/scope/certificate steps below.
- For classic GigaChat OAuth or native SDK credentials, continue below. Ask for the host or key issuer if needed, never the key itself.

## What this skill covers

- Project setup on `developers.sber.ru`
- Building the authorization key from `client_id:client_secret`
- Choosing the right `scope`
- TLS certificates for the Russian Trusted Root CA
- Base environment variables shared by `gigachat`, `langchain-gigachat`, and `gpt2giga`
- Environment auto-discovery: standard clients use loaded `GIGACHAT_*` variables without requiring explicit constructor credentials
- First-pass troubleshooting for auth, SSL, and rate-limit failures

## Workflow

1. If the user does not yet have credentials, guide them through registration and project creation.
2. Use an existing authorization key directly; only encode `client_id:client_secret` when given the raw pair. Explain explicit `.env` loading and keep secret values out of logs.
3. Confirm the account type and pick `GIGACHAT_API_PERS`, `GIGACHAT_API_B2B`, or `GIGACHAT_API_CORP`.
4. Configure TLS verification correctly before suggesting `verify_ssl_certs=False`.
5. Verify connectivity with a minimal chat call on the target model before debugging application code. `get_models()` is useful for discovery but does not prove the account can generate with that model.
6. For SDK or proxy usage, prefer environment variables over hardcoded secrets; if env vars are loaded, show `GigaChat()` / `GigaChatEmbeddings()` without repeating credentials.
7. If a request fails, classify it in this order: TLS, auth, scope, rate limit, then content policy.

## Read these references as needed

- For setup, env vars, token flow, and certificates: `references/auth-and-certs.md`
- For common failures and diagnosis: `references/troubleshooting.md`

## Default output

- prefer CA bundle setup over disabling TLS verification
- do not pass credentials explicitly in starter code when standard `GIGACHAT_*` environment variables are already loaded
- treat connectivity as solved only after a minimal code-level check succeeds
- send the user to the implementation skill only after setup is known-good

## Boundaries

- Do not explain chat payload design here; use `gigachat-sdk-chat`.
- Do not explain function calling here; use `gigachat-sdk-functions`.
- Do not explain LangChain wrappers here; use `langchain-gigachat`.
- Do not explain proxy routing here; use `gpt2giga`.
