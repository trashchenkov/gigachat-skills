# Files

Use this file for uploads, file-backed prompts, and multimodal requests in the native SDK.

## Default path

1. Upload the local file.
2. Keep the returned `file_id`.
3. Pass that file in `attachments` when the model should inspect it.
4. Keep one request limited to one modality.
5. Download generated assets through the files API when needed.

Status: `smoke-covered`

## Main file operations

- upload file
- list files
- get file metadata
- download file content
- delete file

Status: `smoke-covered`

## Version and evidence scope

Baseline 2026-11-16, stable SDK 0.2.4. The bundled file-context scripts test upload prerequisites,
not semantic understanding. An uploaded file ID does not prove the model used the file.
For an understanding check, attach the ID to an actual model request and validate a fact
that is present only in the fixture. Delete uploaded files in `finally`, including after failures.
Use a valid, readable document, not a PDF header without pages.

## Modality rule

Prefer one modality per request until the exact model/API/combination has been checked. This is a conservative integration policy, not a universal claim about all GigaChat releases.

Good:

- image + image
- audio + audio
- document + document

Avoid:

- image + audio
- image + pdf
- audio + pdf

If the application needs multiple modalities, split the work into separate requests and combine results in application code.

Status: `smoke-covered`

## Smoke-covered file-context prerequisites

The lightweight verification scripts cover upload/file-ID prerequisites for:

- single image context
- single audio context
- single PDF context
- multi-image comparison setup

They are smoke checks, not a full semantic benchmark of model understanding. Treat deeper content-understanding claims as source-backed or live-test-specific unless a task runs stronger assertions.

Status: `smoke-covered`

## Known unreliable scenarios

- mixed modalities in one request
- mixed modalities across turns

Status: `caution`

## Size limits

Historical notes list these limits; verify the current endpoint/model documentation before enforcing them:

- audio: 35 MB
- image: 15 MB
- text document: 40 MB
- do not infer that a combined size limit proves a mixed-modality prompt is supported

Treat these as documented limits, not as smoke-covered guarantees for every endpoint path.

Status: `source-backed`

## Complete v2 file-backed request (SDK 0.2.4)

```python
import os
from pathlib import Path
from gigachat import GigaChat

with GigaChat(model=os.environ["GIGACHAT_MODEL"]) as client:
    with Path("facts.txt").open("rb") as source:
        uploaded = client.upload_file(source)
    file_id = uploaded.id_
    try:
        answer = client.chat.create({"messages": [{"role": "user", "content": [
            {"text": "Report the room capacity stated in the attached document."},
            {"files": [{"id": file_id}]},
        ]}]})
        print("".join(p.text or "" for m in answer.messages for p in m.content or []))
    finally:
        client.delete_file(file_id)
```

V1 uses `Messages(..., attachments=[file_id])` instead. Do not put v1 `attachments`
into a v2 content part. Keep uploads and generation in the same configured account.

## Sources

- [Files API](https://developers.sber.ru/docs/ru/gigachat/api/reference/rest/gigachat-api)
- [Published SDK 0.2.4](https://pypi.org/project/gigachat/0.2.4/)

## Decision rules

- if the model must inspect a document or image, upload first and pass the file ID
- if you need raw bytes for a generated image, use the file-content endpoint
- delete transient files in long-running systems
- multiple images in one request are acceptable for comparison tasks

Status: `smoke-covered`
