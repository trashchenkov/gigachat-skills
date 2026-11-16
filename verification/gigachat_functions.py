#!/usr/bin/env python3
from __future__ import annotations

import json

import common


def run(args):
    common.require_live(args)
    common.require_gigachat_auth()
    gigachat_models = common.import_or_skip("gigachat.models")
    with common.native_client(args.model) as client:
        # Explicit retained-v1 check. Native v2 is covered separately by agent tasks.
        Function = gigachat_models.Function
        FunctionParameters = gigachat_models.FunctionParameters
        Chat = gigachat_models.Chat
        Messages = gigachat_models.Messages
        MessagesRole = gigachat_models.MessagesRole
        tool = Function(
            name="get_weather",
            description="Get current weather for a city",
            parameters=FunctionParameters(
                type="object",
                properties={"city": {"type": "string", "description": "City name"}},
                required=["city"],
            ),
        )
        payload = Chat(
            messages=[
                Messages(
                    role=MessagesRole.USER, content="Use the tool for weather in Moscow"
                )
            ],
            functions=[tool],
            function_call={"name": "get_weather"},
        )
        response = client.chat(payload)
        choice = response.choices[0]
        call = choice.message.function_call
        if call is None or call.name != "get_weather":
            raise RuntimeError("expected the forced get_weather call")
        arguments = call.arguments
        if (
            not isinstance(arguments, dict)
            or set(arguments) != {"city"}
            or not isinstance(arguments["city"], str)
        ):
            raise RuntimeError("invalid city arguments")
        # Synthetic local tool data; no weather service is contacted.
        tool_result = {"city": arguments["city"], "temperature_celsius": 20}
        final = client.chat(
            Chat(
                messages=[
                    *payload.messages,
                    choice.message,
                    Messages(
                        role=MessagesRole.FUNCTION,
                        name="get_weather",
                        content=json.dumps(tool_result),
                    ),
                ],
                functions=[tool],
                function_call="none",
            )
        )
        text = common.text_from_native_response(final)
        if "20" not in text:
            raise RuntimeError("final answer did not use the local tool result")
    return {
        "message": "v1 tool executed and its result used in the final answer",
        "model_requests": 2,
    }


if __name__ == "__main__":
    common.main("gigachat_functions.py smoke check", run)
