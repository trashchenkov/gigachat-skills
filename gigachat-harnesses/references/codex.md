# Codex CLI — Responses compatibility gate

Codex CLI custom model providers use `wire_api = "responses"`. Setting a hosted
GigaChat Chat Completions URL or changing only the model ID is not sufficient.
See the [Codex config reference](https://learn.chatgpt.com/docs/config-file/config-reference)
and the [model team's Codex example](https://github.com/salute-developers/gigachat4#codex-cli);
the latter concerns their deployment, not the hosted services tested here.

On 2026-11-30, both AI Studio and Cloud.ru returned HTTP 404 on direct
`POST /v1/responses` with 708B. LiteLLM 1.111.1 with AI Studio passed a small
raw Responses function-call roundtrip, and Codex CLI 0.172.0 accepted a text
turn through it. In the read fixture the gateway streamed structured function
calls, but Codex executed no local tool and did not return the unprompted
marker. **No hosted agentic Codex recipe was verified.** Do not
publish that gateway configuration as a working agent integration.

If a user already has a gateway for the intended provider, verify its
Responses SSE sequence, Codex tool types and return of tool results, then
run the harness fixtures. Use a separate Codex profile and a gateway
credential separate from the provider's real key. Do not weaken sandboxing
or reuse `gpt2giga` solely because it exposes an endpoint called Responses.
