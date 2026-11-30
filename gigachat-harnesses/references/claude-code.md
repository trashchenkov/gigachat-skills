# Claude Code — Anthropic Messages compatibility

`ANTHROPIC_BASE_URL` uses the Anthropic-format route, not OpenAI Chat
Completions. Test streaming `/v1/messages?beta=true` and real tool results,
not only a nonstreaming API request. See the
[Claude Code gateway protocol](https://code.claude.com/docs/en/llm-gateway-protocol#api-formats).
[Anthropic does not support](https://code.claude.com/docs/en/llm-gateway)
routing Claude Code to non-Claude models through third-party gateways.

- **AI Studio:** direct streaming Messages returned HTTP 404 on 2026-11-30.
  A Messages-to-Chat-Completions gateway would need a separate, real Claude Code
  test. There is no verified AI Studio gateway config in this skill.
- **Cloud.ru:** Messages streaming is observable on 708B, but the route is not
  in the [public specification](https://cloud.ru/docs/foundation-models/ug/topics/api-ref__specs).
  Claude Code 2.1.322 completed read, edit, and a bug fix with a scoped shell
  test on this route in headless mode. The test used a local credential relay
  only to keep the real key outside the tool sandbox; the upstream Messages
  protocol was unchanged. Treat the hosted integration as experimental.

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
