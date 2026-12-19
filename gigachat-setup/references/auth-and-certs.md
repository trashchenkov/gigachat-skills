# Auth And Certs

Use this file to get connectivity working before debugging application code.

## Confidence

- `smoke-covered`: covered by a lightweight verification script where practical
- `source-backed`: supported by upstream docs, package metadata, or source
- `inference`: recommendation derived from repeated failure patterns

## Default path

1. Use an existing authorization key from the developer console directly. Only base64-encode `client_id:client_secret` when given the two raw values; do not encode an already-encoded key again.
2. Pick the correct `GIGACHAT_API_*` scope for the account type.
3. Configure TLS verification with the Russian Trusted Root CA.
4. Verify connectivity with `get_models()` or a minimal chat call.
5. Only use `verify_ssl_certs=False` for explicitly local or temporary work.

Status: `smoke-covered`

## Core endpoints

- OAuth token: `https://ngw.devices.sberbank.ru:9443/api/v2/oauth`
- Public REST API contracts: `https://api.giga.chat/v1/` and `https://api.giga.chat/v2/`. The SDK method chooses the contract; do not blindly append `/v2` to a legacy `/api/v1/` base.
- Historical public REST v1 base: `https://gigachat.devices.sberbank.ru/api/v1/`. You may see it in older notebooks, tutorials, or copied configs. Treat it as a migration signal, not as a fallback. For a live request based on such an example, replace the full base with `https://api.giga.chat/v1/` and keep the method path (for example, `/models` or `/chat/completions`). Do not carry over `/api/v1/` or switch the example to API v2 just because the host changed.
- Keep an explicitly provisioned account-specific endpoint if it is not the retired public base. The public REST migration does not change the OAuth token endpoint above. See the [API migration notice](https://developers.sber.ru/docs/ru/gigachat/api/reference/rest/gigachat-api).

Status: `source-backed`

## Authorization model

1. Build the authorization key from `client_id:client_secret`, encoded as base64.
2. Send it to the OAuth endpoint with `Authorization: Basic <base64_key>`.
3. Include `RqUID: <uuid>` and `scope=<GIGACHAT_API_...>`.
4. Use the returned `access_token` as `Authorization: Bearer <token>` for API calls.
5. Token lifetime is 30 minutes.

Status: `source-backed`

## Scope selection

- `GIGACHAT_API_PERS`: individuals
- `GIGACHAT_API_B2B`: business prepaid packages
- `GIGACHAT_API_CORP`: business pay-as-you-go

If scope does not match the account type, auth usually fails even if credentials are valid.

Status: `source-backed`

## Environment variables

Standard GigaChat clients read their usual environment variables automatically when they are present. If credentials and settings are already loaded into the process environment, do not repeat them in code. Prefer:

```python
from gigachat import GigaChat

with GigaChat() as client:
    print(client.get_models())
```

over hardcoding credentials in constructors.

Common variables:

- `GIGACHAT_CREDENTIALS`
- `GIGACHAT_SCOPE`
- `GIGACHAT_BASE_URL`
- `GIGACHAT_AUTH_URL`
- `GIGACHAT_VERIFY_SSL_CERTS`
- `GIGACHAT_CA_BUNDLE_FILE`
- `GIGACHAT_ACCESS_TOKEN`
- `GIGACHAT_USER`
- `GIGACHAT_PASSWORD`

Pass explicit constructor arguments only when overriding environment defaults for a specific process or test.

Status: `smoke-covered`

## Loading configuration

Clients read variables already present in the process. A `.env` file is not the process
environment: load it with `python-dotenv` in the application, or export variables before launch.
An example file should contain placeholders, never a real key. For direct new v2 code select
stable SDK `0.2.4`; LangChain stable `0.5.1` retains v1. Do not infer API version from a model name.
Never ask the coding agent to print or paste an authorization key to test connectivity.

## Certificate rule

GigaChat depends on the Russian Trusted Root CA. Without it, certificate validation failures are common.

Preferred approaches:

1. Install the CA into the system trust store.
2. Append the CA to `certifi`.
3. Pass the CA path explicitly with `ca_bundle_file` or `GIGACHAT_CA_BUNDLE_FILE`.

Fallback for development only:

- `verify_ssl_certs=False`

Status: `smoke-covered`

## Minimal connectivity check

Use this as the first code-level check after env and cert setup.

```python
from gigachat import GigaChat

# Uses GIGACHAT_* environment variables when they are already loaded.
with GigaChat() as client:
    print(client.get_models())
```

If a test must override the environment explicitly, pass only the changed fields:

```python
from gigachat import GigaChat

with GigaChat(scope="GIGACHAT_API_PERS") as client:
    print(client.get_models())
```

Status: `smoke-covered`

## Sources

Version baseline: 2026-11-16.

- [GigaChat access setup](https://developers.sber.ru/docs/ru/gigachat/quickstart/ind-create-project)
- [Stable SDK 0.2.4](https://pypi.org/project/gigachat/0.2.4/)
- [API reference](https://developers.sber.ru/docs/ru/gigachat/api/reference/rest/gigachat-api)

## Model-list response shape

`get_models()` returns a `Models` object. The actual model list is
`client.get_models().data`; model IDs are `model.id_`. Do not iterate or index the
outer response as a Python list. Choose an available generation model explicitly
before sending a chat request.

## Next step

After the minimal connectivity check succeeds, continue in the implementation skill that matches the integration layer:

- native SDK chat or files -> `gigachat-sdk-*`
- LangChain integration -> `langchain-gigachat`
- compatibility proxy -> `gpt2giga`
