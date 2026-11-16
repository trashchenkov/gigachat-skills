#!/usr/bin/env python3
from __future__ import annotations

import common


def run(args):
    common.require_live(args)
    common.import_or_skip("langchain_gigachat.chat_models")
    image = common.fixture_file("image", None)
    pdf = common.fixture_file("pdf", None)
    with common.native_client(args.model) as client:
        uploaded_ids = []
        try:
            image_id = common.upload_file_best_effort(client, image)
            uploaded_ids.append(image_id)
            pdf_id = common.upload_file_best_effort(client, pdf)
            uploaded_ids.append(pdf_id)
        finally:
            for file_id in reversed(uploaded_ids):
                client.delete_file(file_id)
    return {
        "status": "pass",
        "message": "LangChain mixed-context prerequisites uploaded through underlying SDK; actual multi-turn mixed modality remains a caution scenario",
        "caution": True,
        "file_ids": [image_id[:24], pdf_id[:24]],
    }


if __name__ == "__main__":
    common.main("langchain_multiturn_mixed_context.py caution smoke check", run)
