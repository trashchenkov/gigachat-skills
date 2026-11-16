# LangChain chat models

Version baseline: **2026-11-16**. Stable `langchain-gigachat==0.5.1` uses GigaChat API v1.
The preview combination `langchain-gigachat==0.5.3a1` + `gigachat==0.3.0a1` adds opt-in v2.
Do not silently change the user's environment to an alpha release.

## Stable minimal example

```python
import os
from langchain_gigachat import GigaChat

llm = GigaChat(model=os.environ["GIGACHAT_MODEL"])
try:
    print(llm.invoke("Reply briefly: hello").content)
finally:
    llm._client.close()  # 0.5.1 has no public close(); see lifecycle note below.
```

Use loaded `GIGACHAT_*` variables for auth/TLS. Load `.env` explicitly if the application uses it.
Use `invoke` / `ainvoke` and `stream` / `astream`; do not generate removed `predict` methods.
Keep system instructions at the beginning; a system message inserted mid-history is rejected
by GigaChat in both API contracts.

## Preview v2: explicit opt-in

Install the two preview versions together, then construct:

```python
llm = GigaChat(model=os.environ["GIGACHAT_MODEL"], use_api_v2=True)
```

| Capability | Stable 0.5.1 / v1 | Preview 0.5.3a1 / v2 |
|---|---|---|
| Require some tool | `tool_choice="any"` is rejected | `"any"` and `"required"` require at least one call |
| Force a named tool | supported | supported |
| Union arguments such as `int | str` | adapter rejects the schema | accepts `anyOf`; model can supply a number or string |
| Multiple tool calls in one response | do not assume | opt in with `parallel_tool_calls=True`; execution is still owned by the app |
| Native JSON Schema response | distinguish from function-calling extraction | `with_structured_output(..., method="json_schema")` |

Model/account support and the actual returned arguments still need validation.
Requiring a call does not guarantee correct arguments.

## Tool-result exchange

Define tools with LangChain `@tool`, then bind with `llm.bind_tools([...])`.
Read `AIMessage.tool_calls`, validate names and arguments, execute the selected tool,
and append the full `AIMessage` plus one `ToolMessage` per result. Each `ToolMessage`
uses `tool_call_id=call["id"]`; its content can be JSON serialized with `json.dumps`.
Make a second model request for the final answer. Use a bounded loop for general agents.
`bind_tools` describes tools; it does not execute their Python functions.

For a forced first call, do not keep forcing on the final synthesis request. Use a model
binding that permits a text answer, or set `tool_choice="none"` for that request.

## Structured output

`with_structured_output(MyModel)` may implement extraction through tool calling; it is
not evidence that native JSON Schema was used. State `method` explicitly when that distinction
matters, and test the selected method/API/version. Pydantic validates the returned fields;
it does not prove that the answer is factually correct. For a factual structured answer,
include the verified tool results or the conversation containing them in the structured
request. A new prompt with only a schema and a question does not inherit prior calls
made through the same model instance.

## Async and dependencies

Stable adapter **0.5.1 has no public `close()` / `aclose()` methods**. For an explicitly
owned instance in a pinned 0.5.1 integration, its cached SDK client can be closed through
`llm._client.close()` (or `await llm._client.aclose()` in the owning async loop).
This is a private, version-specific workaround; do not present it as a general LangChain API.
Preview 0.5.3a1 exposes public lifecycle methods, so use `llm.close()` / `await llm.aclose()` there.
Never transfer a lifecycle example between these versions without checking the installed class.

Stable and preview SDK lines use different transports. Pass a custom HTTP client only after
checking the installed SDK dependency (`httpx` vs `httpx2`). Use the version-appropriate async close path in the owning loop; avoid sharing a client across event loops. Avoid stacked retry policies.
LangChain Core and Python requirements come from the installed adapter metadata.

## Sources

- [Stable adapter 0.5.1](https://pypi.org/project/langchain-gigachat/0.5.1/)
- [Preview adapter 0.5.3a1 and dependencies](https://pypi.org/project/langchain-gigachat/0.5.3a1/)
- [v2 introduction](https://github.com/ai-forever/langchain-gigachat/releases/tag/v0.5.2a1)
- [LangChain tools and messages](https://docs.langchain.com/oss/python/langchain/tools)
