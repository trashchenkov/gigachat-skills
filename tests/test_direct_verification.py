"""Offline checks for the direct API smoke (no credentials or network)."""

import io
import json
import os
import sys
import unittest
from contextlib import redirect_stdout
from email.message import Message
from http.client import BadStatusLine
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "verification"))
import gigachat_direct_http as direct


def response(content, **extra):
    return {"choices": [{"message": {"content": content, **extra}}]}


class DirectVerificationTests(unittest.TestCase):
    def test_full_roundtrip_forwards_generated_receipt_and_matching_call_id(self):
        call = {
            "id": "call-42",
            "type": "function",
            "function": {"name": "get_room_capacity", "arguments": '{"room":"A-101"}'},
        }

        def fake_chat(*, messages, **kwargs):
            if kwargs.get("stream"):
                return None
            if not kwargs:
                return response("Hi")
            if isinstance(kwargs["tool_choice"], dict):
                self.assertNotIn("receipt-value", str(messages))
                result = response(None, tool_calls=[call])
                result["choices"][0]["finish_reason"] = "tool_calls"
                return result
            self.assertEqual(messages[-2]["tool_calls"], [call])
            self.assertEqual(messages[-1]["tool_call_id"], "call-42")
            tool_result = json.loads(messages[-1]["content"])
            self.assertEqual(
                tool_result,
                {"room": "A-101", "capacity": 24, "receipt": "receipt-value"},
            )
            return response(tool_result["receipt"])

        with patch.object(direct.secrets, "token_hex", return_value="receipt-value"):
            self.assertEqual(
                list(direct.check_contract(fake_chat)),
                ["text", "tool_roundtrip", "text_sse"],
            )

    def test_rejects_tool_calls_rendered_as_text_even_if_http_succeeded(self):
        cases = iter([response("Hi"), response('get_room_capacity({"room":"A-101"})')])
        with self.assertRaises(direct.SmokeError):
            list(direct.check_contract(lambda **kwargs: next(cases)))

    def test_rejects_final_answer_that_does_not_use_tool_receipt(self):
        result = response(
            None,
            tool_calls=[
                {
                    "id": "call-1",
                    "type": "function",
                    "function": {
                        "name": "get_room_capacity",
                        "arguments": '{"room":"A-101"}',
                    },
                }
            ],
        )
        result["choices"][0]["finish_reason"] = "tool_calls"
        cases = iter([response("Hi"), result, response("The room fits 24.")])
        with self.assertRaisesRegex(direct.SmokeError, "expected_final_answer"):
            list(direct.check_contract(lambda **kwargs: next(cases)))

    def test_stream_requires_text_and_done(self):
        lines = [
            b": comment\r\n",
            b'data: {"choices":[\r\n',
            b'data: {"delta":{"content":"hi"}}]}\r\n',
            b"\r\n",
        ]
        direct.check_text_stream(direct.sse_events([*lines, b"data: [DONE]\n", b"\n"]))
        for stream in (lines, [b"data: [DONE]\n"]):
            with self.assertRaises(direct.SmokeError):
                direct.check_text_stream(direct.sse_events(stream))

    def test_rejects_incomplete_text_even_if_present(self):
        for finish in ("content_filter", "length"):
            payload = response("partial text")
            payload["choices"][0]["finish_reason"] = finish
            with (
                self.subTest(finish=finish),
                self.assertRaisesRegex(direct.SmokeError, "incomplete_text"),
            ):
                list(direct.check_contract(lambda payload=payload, **kwargs: payload))

    def test_malformed_http_status_is_reported_without_raw_data(self):
        with (
            patch.dict(os.environ, {"GIGACHAT_AISTUDIO_API_KEY": "sentinel"}),
            patch.object(direct, "make_chat", side_effect=BadStatusLine("raw secret")),
            redirect_stdout(io.StringIO()) as out,
        ):
            self.assertEqual(
                direct.main(
                    ["--provider", "studio", "--model", "model", "--live", "--json"]
                ),
                1,
            )
        self.assertEqual(json.loads(out.getvalue())["reason"], "transport_error")
        self.assertNotIn("raw secret", out.getvalue())

    def test_offline_by_default_even_with_key(self):
        with (
            patch.dict(os.environ, {"GIGACHAT_AISTUDIO_API_KEY": "sentinel"}),
            patch.object(direct, "make_chat") as chat,
            redirect_stdout(io.StringIO()) as out,
        ):
            self.assertEqual(
                direct.main(["--provider", "studio", "--model", "model", "--json"]), 0
            )
        chat.assert_not_called()
        self.assertEqual(json.loads(out.getvalue())["status"], "skip")

    def test_billing_response_classified_without_exposing_body_or_secret(self):
        with (
            patch.dict(os.environ, {"CLOUDRU_API_KEY": "sentinel"}),
            patch.object(
                direct,
                "make_chat",
                side_effect=HTTPError("url", 402, "secret-body", Message(), None),
            ),
            redirect_stdout(io.StringIO()) as out,
        ):
            self.assertEqual(
                direct.main(
                    ["--provider", "cloud", "--model", "model", "--live", "--json"]
                ),
                1,
            )
        self.assertEqual(json.loads(out.getvalue())["reason"], "billing_or_entitlement")
        self.assertNotIn("sentinel", out.getvalue())
        self.assertNotIn("secret-body", out.getvalue())


if __name__ == "__main__":
    unittest.main()
