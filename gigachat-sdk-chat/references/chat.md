# Chat: choose the API contract explicitly

Version baseline: **2026-11-16**, stable `gigachat==0.2.4`. The June notes were correct for
`0.2.1`; the published stable SDK now exposes both contracts. Preserve v1 when maintaining an
existing integration; prefer v2 for new direct-SDK code. API version, SDK version, and model
name are separate choices. Do not install an alpha just to use native SDK v2.

## Native v2: minimal example

```python
import os
from gigachat import GigaChat

with GigaChat(model=os.environ["GIGACHAT_MODEL"]) as client:
    response = client.chat.create("Explain recursion in one sentence.")
    text = "".join(part.text or "" for msg in response.messages for part in msg.content or [])
    print(text)
```

Use an account-accessible model, selected with `get_models()`, rather than assuming a particular
model is available. Standard loaded `GIGACHAT_*` variables supply authentication and TLS settings.
A `.env` file must be loaded into the process explicitly, for example with `load_dotenv()`.

## Explicit v2 history and generation parameters

```python
payload = {
    "model": os.environ["GIGACHAT_MODEL"],
    "messages": [
        {"role": "system", "content": [{"text": "Reply briefly."}]},
        {"role": "user", "content": [{"text": "My name is Alex."}]},
        {"role": "assistant", "content": [{"text": "Hello, Alex."}]},
        {"role": "user", "content": [{"text": "What is my name?"}]},
    ],
    "model_options": {"max_tokens": 64},
}
# Inside the same client context:
response = client.chat.create(payload)
```

Without explicit server-side history configuration, send all needed messages each time.
`X-Session-ID` prompt caching does not replace sending conversation history. Keep the system
message at the beginning; GigaChat rejects system messages inserted between dialogue turns.
Typed v2 models include `ChatCompletionRequest` and `ChatMessage`.

In HTTP API v2, generation parameters belong in `model_options`. SDK `0.2.4` normalizes top-level
`max_tokens` into that object; `0.2.3` did not. This is SDK normalization, not an alternate HTTP
contract. Prefer the explicit nested form in new code.

## v2 streaming and async

```python
with GigaChat(model=os.environ["GIGACHAT_MODEL"]) as client:
    for chunk in client.chat.stream("Write a short poem."):
        for message in chunk.messages or []:
            for part in message.content or []:
                if part.text:
                    print(part.text, end="", flush=True)
```

For async v2 use `await client.achat.create(...)` and `client.achat.stream(...)` with
`async with GigaChat(...)`. In a script, `asyncio.run(main())` owns the event loop;
in a notebook use `await main()` instead. Do not reuse an async client across separate
`asyncio.run()` calls. Close clients in their owning loop to avoid `Event loop is closed`.

## Retained v1 compatibility path

```python
from gigachat import GigaChat
from gigachat.models import Chat, Messages, MessagesRole

with GigaChat(model=os.environ["GIGACHAT_MODEL"]) as client:
    answer = client.chat(Chat(messages=[Messages(role=MessagesRole.USER, content="Hello")]))
    print(answer.choices[0].message.content)
```

For v1 use `client.stream(...)`, `client.achat(...)`, and `client.astream(...)`.
V1 streaming text is in `choices[0].delta.content`; v2 uses structured `messages/content`.
Never parse a v2 response as `choices[0]`, or send v1 `functions` fields to a v2 request.

## Sources and validation

- [Published SDK 0.2.4](https://pypi.org/project/gigachat/0.2.4/)
- [SDK migration guide](https://github.com/ai-forever/gigachat/blob/efdc363a164b3a4def2f77af8c00bd4a73e4d971/MIGRATION_GUIDE.md)
- [API v2 reference](https://developers.sber.ru/docs/ru/gigachat/api/reference/rest/post-chat-v-2)

Run the matching v1/v2 smoke check for the installed version. Syntax checks alone do not establish
API behavior. For tools use `gigachat-sdk-functions`; for files use `gigachat-sdk-files-embeddings`.
