"""Opt-in Chat Completions smoke for AI Studio and Cloud.ru (stdlib only)."""

import argparse
import json
import os
import secrets
from http.client import HTTPException
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener

PROVIDERS = {
    "studio": ("https://api.aistudio.giga.chat/v1", "GIGACHAT_AISTUDIO_API_KEY"),
    "cloud": ("https://foundation-models.api.cloud.ru/v1", "CLOUDRU_API_KEY"),
}
HTTP_REASONS = {
    401: "authentication",
    402: "billing_or_entitlement",
    403: "access_denied",
    404: "route_or_model_not_found",
    429: "rate_limit",
}
TOOL_NAME = "get_room_capacity"
TOOL = {
    "type": "function",
    "function": {
        "name": TOOL_NAME,
        "description": "Look up the current capacity of the requested room.",
        "parameters": {
            "type": "object",
            "properties": {"room": {"type": "string"}},
            "required": ["room"],
        },
    },
}


class SmokeError(Exception):
    pass


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        # Never send the provider's bearer key to a redirected URL.
        return None


def text_of(message):
    return isinstance(message.get("content"), str) and bool(message["content"].strip())


def completed_message(response):
    choice = response["choices"][0]
    if choice.get("finish_reason") in ("content_filter", "length"):
        raise SmokeError("incomplete_text_response")
    return choice["message"]


def sse_events(lines):
    data = []
    for raw in lines:
        line = raw.decode("utf-8").rstrip("\r\n")
        if not line:
            if data:
                yield "\n".join(data)
                data.clear()
        elif line.startswith("data:"):
            data.append(line[5:].removeprefix(" "))
    if data:
        yield "\n".join(data)


def check_text_stream(events):
    has_text = False
    for event in events:
        if event == "[DONE]":
            if has_text:
                return
            break
        chunk = json.loads(event)
        if "error" in chunk:
            raise SmokeError("stream_error")
        for choice in chunk.get("choices", []):
            if choice.get("finish_reason") == "content_filter":
                raise SmokeError("stream_content_filter")
            has_text |= text_of(choice.get("delta", {}))
    raise SmokeError("expected_text_delta_and_done")


def check_contract(chat):
    prompt = [{"role": "user", "content": "Say hello in one short sentence."}]
    if not text_of(completed_message(chat(messages=prompt))):
        raise SmokeError("expected_text")
    yield "text"

    messages = [
        {
            "role": "user",
            "content": (
                "Use get_room_capacity for room A-101. After you receive its "
                "result, reply with the receipt value exactly as supplied."
            ),
        }
    ]
    result = chat(
        messages=messages,
        tools=[TOOL],
        tool_choice={"type": "function", "function": {"name": TOOL_NAME}},
    )
    choice = result["choices"][0]
    calls = choice["message"].get("tool_calls") or []
    if choice.get("finish_reason") != "tool_calls" or len(calls) != 1:
        raise SmokeError("expected_one_structured_tool_call")
    call = calls[0]
    call_id = call.get("id")
    function = call["function"]
    if (
        not isinstance(call_id, str)
        or not call_id.strip()
        or call.get("type") != "function"
        or function.get("name") != TOOL_NAME
        or json.loads(function["arguments"]) != {"room": "A-101"}
    ):
        raise SmokeError("invalid_structured_tool_call")
    # The local tool value is generated after the first response; it cannot be guessed from the prompt.
    receipt = secrets.token_hex(8)
    tool_output = {"room": "A-101", "capacity": 24, "receipt": receipt}
    final = chat(
        messages=[
            *messages,
            {"role": "assistant", "content": None, "tool_calls": [call]},
            {
                "role": "tool",
                "tool_call_id": call_id,
                "content": json.dumps(tool_output),
            },
        ],
        tools=[TOOL],
        tool_choice="none",
    )
    final_message = completed_message(final)
    if (
        final_message.get("tool_calls")
        or not text_of(final_message)
        or receipt not in final_message["content"]
    ):
        raise SmokeError("expected_final_answer_using_tool_result")
    yield "tool_roundtrip"

    chat(messages=prompt, stream=True)
    yield "text_sse"


def make_chat(base_url, model, api_key):
    opener = build_opener(NoRedirect())

    def chat(*, stream=False, **kwargs):
        request = Request(
            f"{base_url}/chat/completions",
            data=json.dumps(
                {"model": model, "max_tokens": 1024, "stream": stream, **kwargs}
            ).encode(),
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
                "Accept": "text/event-stream" if stream else "application/json",
            },
            method="POST",
        )
        with opener.open(request, timeout=60) as response:
            if stream:
                if response.headers.get_content_type() != "text/event-stream":
                    raise SmokeError("expected_event_stream")
                check_text_stream(sse_events(response))
                return None
            return json.load(response)

    return chat


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--provider", required=True, choices=PROVIDERS)
    parser.add_argument("--model", required=True)
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    base_url, key_env = PROVIDERS[args.provider]
    checks = []
    report = {"provider": args.provider, "model": args.model, "checks": checks}

    def outcome(status, reason=None, **data):
        report.update(status=status, **data)
        if reason:
            report["reason"] = reason
        print(
            json.dumps(report)
            if args.json
            else f"{status.upper()}: {reason or ', '.join(checks)}"
        )
        return int(status == "fail")

    if not args.live:
        return outcome("skip", "pass --live to make network requests")
    api_key = os.environ.get(key_env)
    if not api_key:
        return outcome("skip", f"missing {key_env}")
    try:
        checks.extend(check_contract(make_chat(base_url, args.model, api_key)))
    except HTTPError as error:
        code = error.code
        error.close()
        return outcome("fail", HTTP_REASONS.get(code, "http_error"), http_status=code)
    except (URLError, OSError, HTTPException):
        return outcome("fail", "transport_error")
    except SmokeError as error:
        return outcome("fail", str(error))
    except (KeyError, IndexError, TypeError, AttributeError, ValueError):
        return outcome("fail", "invalid_response_shape")
    return outcome("pass")


if __name__ == "__main__":
    raise SystemExit(main())
