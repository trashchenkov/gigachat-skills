# Native function calling

Baseline: stable `gigachat==0.2.4`, checked 2026-11-16. The SDK exposes v1 and v2;
choose one before building schemas or parsing responses. The model requests a call;
application code validates arguments, executes the function, and returns the result.

## Complete v2 exchange

```python
import os
from gigachat import GigaChat

rooms = {"A-101": 24, "B-202": 40}
spec = {
    "name": "get_room_info",
    "description": "Read the capacity of a room from the reference data.",
    "parameters": {
        "type": "object",
        "properties": {"room": {"type": "string", "description": "Room code, e.g. A-101"}},
        "required": ["room"],
    },
}
tools = [{"functions": {"specifications": [spec]}}]
history = [{"role": "user", "content": [{"text": "How many seats are in A-101?"}]}]
with GigaChat(model=os.environ["GIGACHAT_MODEL"]) as client:
    first = client.chat.create({
        "messages": history, "tools": tools,
        "tool_config": {"mode": "forced", "function_name": "get_room_info"},
    })
    calls = [p.function_call for m in first.messages for p in m.content or [] if p.function_call]
    if not calls:
        raise RuntimeError("Expected a function call")
    history.extend(m.model_dump(by_alias=True, exclude_none=True) for m in first.messages)
    for call in calls:
        args = call.arguments
        if call.name != "get_room_info" or not isinstance(args, dict) or set(args) != {"room"}:
            raise ValueError("Unexpected tool or arguments")
        room = args["room"]
        if not isinstance(room, str) or room not in rooms:
            raise ValueError("Unknown room")
        result = {"name": call.name, "result": {"room": room, "capacity": rooms[room]}}
        if call.id_ is not None:
            result["id"] = call.id_
        history.append({"role": "tool", "content": [{"function_result": result}]})
    final = client.chat.create({"messages": history, "tools": tools, "tool_config": {"mode": "none"}})
    print("".join(p.text or "" for m in final.messages for p in m.content or []))
```

This forces one known lookup and then permits a final textual answer. For a general agent,
repeat the exchange with a bounded step limit and the application's chosen tool policy.
Preserve returned assistant messages, including `tools_state_id`; keep each result associated
with its call ID when present. Multiple calls in one model response do not execute themselves.

## Contract differences

| Operation | v1 | v2 |
|---|---|---|
| SDK method | `client.chat(...)` | `client.chat.create(...)` |
| Function schema | `functions=[spec]` | `tools=[{"functions": {"specifications": [spec]}}]` |
| Selection | `function_call="auto"`, `"none"`, `{"name": "..."}` | `tool_config` with `mode="auto"`, `"none"`, or `"forced"` plus `function_name` |
| Returned call | `choices[0].message.function_call` | `messages[*].content[*].function_call` |
| Result message | role `function`, JSON-serialized content | role `tool`, a `function_result` content part |

For v1 append the complete assistant call message and a function result serialized with
`json.dumps(...)`, then issue a second request. Do not return arbitrary plain text where
GigaChat expects JSON. SDK `0.2.4` validates known v2 `mode` values before sending.
LangChain `tool_choice` names are adapter options, not native `tool_config` values.

## Schemas and built-ins

Use explicit descriptions and validate received arguments. Simple schemas are easiest to debug;
`anyOf` support depends on the API/adapter version, so do not impose v1 limitations on v2.
Built-in names also differ: v1 `text2image` / `text2model3d` are not v2 tool names;
v2 exposes tool objects such as `image_generate` and `model_3d_generate` where available.
Availability depends on the model and account. Download returned assets through the files API.

## Sources

- [Published SDK 0.2.4](https://pypi.org/project/gigachat/0.2.4/)
- [Migration guide](https://github.com/ai-forever/gigachat/blob/efdc363a164b3a4def2f77af8c00bd4a73e4d971/MIGRATION_GUIDE.md)
- [Functions guide](https://developers.sber.ru/docs/ru/gigachat/guides/functions/overview)

A check that only receives a tool call does not verify execution or the second request.
