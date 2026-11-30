# Claude Code — Anthropic Messages compatibility

`ANTHROPIC_BASE_URL` uses the Anthropic-format route, not OpenAI Chat
Completions. Test streaming `/v1/messages?beta=true` and real tool results,
not only a nonstreaming API request. See the
[Claude Code gateway protocol](https://code.claude.com/docs/en/llm-gateway-protocol#api-formats).
[Anthropic does not support](https://code.claude.com/docs/en/llm-gateway)
routing Claude Code to non-Claude models through third-party gateways.

- **AI Studio:** direct streaming Messages returned HTTP 404.
  **Claude Code 2.1.322 through LiteLLM 1.111.1** passed the read, edit, and bug
  fix with a scoped shell test. LiteLLM translated Anthropic Messages to AI
  Studio Chat Completions. The direct Cloud.ru result below is separate.
- **Cloud.ru:** Messages streaming is observable on 708B, but the route is not
  in the [public specification](https://cloud.ru/docs/foundation-models/ug/topics/api-ref__specs).
  Claude Code 2.1.322 completed read, edit, and a bug fix with a scoped shell
  test on this route in headless mode. The test used a local credential relay
  only to keep the real key outside the tool sandbox; the upstream Messages
  protocol was unchanged. Treat the direct integration as experimental.
  The separate **Cloud.ru via LiteLLM** route also passed read, edit, fix,
  and the shell test. It uses documented Chat Completions upstream.

## AI Studio or Cloud.ru via LiteLLM

Start the [gateway using the verified configuration for your provider](litellm.md).
Use the gateway origin without `/v1` and a gateway key, not the provider key.
For Cloud.ru replace the model alias below with `gigachat4-cloud`.
Run a scoped smoke test from an isolated workspace containing a synthetic
`case-note.txt`:

```bash
ANTHROPIC_BASE_URL=http://127.0.0.1:4000 \
ANTHROPIC_AUTH_TOKEN="$LITELLM_CLIENT_KEY" \
claude -p --safe-mode --no-session-persistence --strict-mcp-config \
  --setting-sources '' --output-format stream-json --verbose \
  --permission-mode dontAsk --model 'gigachat4-studio' \
  --tools Read --allowed-tools Read \
  -- 'Read case-note.txt and report its marker.'
```

The full test used ordinary Read/Edit/Bash and an exact permitted local test
command. This does not verify model-tier switching, remote features, or
Anthropic-hosted tools.

## Cloud.ru setup, experimental

Use Bearer auth and the origin without the `/v1` suffix. In a disposable
workspace containing a synthetic `case-note.txt`, with `CLOUDRU_API_KEY` already
in the environment:

```bash
ANTHROPIC_BASE_URL=https://foundation-models.api.cloud.ru \
ANTHROPIC_AUTH_TOKEN="$CLOUDRU_API_KEY" \
claude -p --safe-mode --no-session-persistence --strict-mcp-config \
  --setting-sources '' --output-format stream-json --verbose \
  --permission-mode dontAsk --model 'GigaChat/GigaChat-4-708B-A41' \
  --tools Read --allowed-tools Read \
  -- 'Read case-note.txt and report its marker.'
```

For full verification, permit the specific edit path and exact test command
in the fixture only; do not persist these permissions in user settings. A
request reaching the provider does not guarantee the local Claude tool could
finish. Claude can protect filenames such as `settings.json`; test an ordinary
fixture such as `polling.json` rather than overriding protected settings or
bypassing permissions.
