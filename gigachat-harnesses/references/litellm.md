# LiteLLM gateway for AI Studio

Use this gateway when an existing client requires Responses or Anthropic
Messages. For a client that already speaks Chat Completions, use the direct
provider route instead.

The tested model alias is `gigachat4-studio` for AI Studio 708B. The
[configuration](../assets/litellm-aistudio.yaml) selects the `custom_openai`
adapter. It does not opt into native Responses or Messages passthrough:
LiteLLM translates to the AI Studio Chat Completions API. Only the listed
client modes and tests are verified, not all operations in either protocol.

## Run a temporary loopback instance

Use LiteLLM Proxy 1.111.1 for reproducing the test. With
`GIGACHAT_AISTUDIO_API_KEY` and a fresh `LITELLM_MASTER_KEY` already in your
environment, run the following from the skill folder. The gateway key and
the upstream provider key must be different. Do not put either in the YAML.

```bash
printf '%s\n' "$GIGACHAT_AISTUDIO_API_KEY" "$LITELLM_MASTER_KEY" |
  docker run -i --rm -p 127.0.0.1:4000:4000 \
    --mount "type=bind,src=$PWD/assets/litellm-aistudio.yaml,dst=/tmp/litellm.yaml,readonly" \
    --entrypoint /bin/sh ghcr.io/berriai/litellm:v1.111.1 -c '
      set -eu
      IFS= read -r GIGACHAT_AISTUDIO_API_KEY
      IFS= read -r LITELLM_MASTER_KEY
      export GIGACHAT_AISTUDIO_API_KEY LITELLM_MASTER_KEY
      exec litellm --host 0.0.0.0 --port 4000 --config /tmp/litellm.yaml
    '
```

For a single-user, disposable loopback smoke, set
`LITELLM_CLIENT_KEY` to the ephemeral `LITELLM_MASTER_KEY` only in the client
test environment. For shared or persistent use, configure scoped LiteLLM
virtual keys instead of giving clients the master key. Keep keys out of the agent workspace and tool subprocesses.
Keep the client's usual sandbox and permissions; a working gateway does not
grant local file or shell permissions.

For client-specific setup see [Codex CLI](codex.md) and
[Claude Code](claude-code.md). The previous Cloud.ru Messages route is
separate; this YAML and its test claims are **only** for AI Studio.
