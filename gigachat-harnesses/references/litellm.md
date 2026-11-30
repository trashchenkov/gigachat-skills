# LiteLLM gateway for hosted GigaChat 4

Use this gateway when an existing client requires Responses or Anthropic
Messages. For a client that already speaks Chat Completions, use the direct
provider route instead.

| Provider | Gateway alias | Upstream model | Config | Provider key |
|---|---|---|---|---|
| AI Studio | `gigachat4-studio` | `GigaChat-4-708B-A41B` | [YAML](../assets/litellm-aistudio.yaml) | `GIGACHAT_AISTUDIO_API_KEY` |
| Cloud.ru | `gigachat4-cloud` | `GigaChat/GigaChat-4-708B-A41` | [YAML](../assets/litellm-cloudru.yaml) | `CLOUDRU_API_KEY` |

Both configs select `custom_openai` and translate to the provider's Chat
Completions API, without opting into native Responses or Messages. Only
the tested client modes and operations are verified.

## Run a temporary loopback instance

Use LiteLLM Proxy 1.111.1 to reproduce the test. In the skill folder, select
your provider's YAML and exported key variable. Set a fresh
`LITELLM_MASTER_KEY`, different from the upstream key. Do not put either key
in the YAML.

```bash
CONFIG=assets/litellm-aistudio.yaml
UPSTREAM_KEY_ENV=GIGACHAT_AISTUDIO_API_KEY
# For Cloud.ru use the following two values instead:
# CONFIG=assets/litellm-cloudru.yaml
# UPSTREAM_KEY_ENV=CLOUDRU_API_KEY

printenv "$UPSTREAM_KEY_ENV" >/dev/null &&
  [ -n "${LITELLM_MASTER_KEY:-}" ] &&
  {
    printenv "$UPSTREAM_KEY_ENV"
    printf '%s\n' "$LITELLM_MASTER_KEY"
  } | docker run -i --rm -p 127.0.0.1:4000:4000 \
    --mount "type=bind,src=$PWD/$CONFIG,dst=/tmp/litellm.yaml,readonly" \
    --entrypoint /bin/sh ghcr.io/berriai/litellm:v1.111.1 -c '
      set -eu
      IFS= read -r provider_key
      IFS= read -r LITELLM_MASTER_KEY
      test -n "$provider_key" && test -n "$LITELLM_MASTER_KEY"
      export "$1=$provider_key" LITELLM_MASTER_KEY
      unset provider_key
      exec litellm --host 0.0.0.0 --port 4000 --config /tmp/litellm.yaml
    ' _ "$UPSTREAM_KEY_ENV"
```

For a single-user, disposable loopback smoke, set
`LITELLM_CLIENT_KEY` to the ephemeral `LITELLM_MASTER_KEY` only in the client
test environment. For shared or persistent use, configure scoped LiteLLM
virtual keys instead of giving clients the master key. Keep keys out of the
agent workspace and tool subprocesses. Keep the client's usual sandbox and
permissions; a gateway does not grant local file or shell permissions.

For client-specific setup see [Codex CLI](codex.md) and
[Claude Code](claude-code.md). The direct, undocumented Cloud.ru Messages
route is separate and is not required by either gateway configuration.
