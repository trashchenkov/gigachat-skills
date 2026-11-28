---
name: gigachat-sdk-files-embeddings
description: >-
  Uses the official GigaChat Python SDK for file storage, multimodal inputs, and
  text embeddings. Use when uploading documents or images, downloading generated
  assets, or building retrieval systems with embeddings directly on top of the
  gigachat package.
---

# GigaChat SDK Files And Embeddings

Use this skill for storage and vector workflows in the official SDK. For direct AI Studio / Cloud.ru, use `gigachat-compatible-api` to confirm the provider-specific file or embeddings contract; native methods do not imply direct support.

## What this skill covers

- file upload, listing, download, delete
- supported file types and practical size limits
- multimodal workflows that depend on stored file IDs
- embeddings requests and model choice
- batching guidance for embeddings

## Workflow

1. If the task is pure text generation, use `gigachat-sdk-chat` instead.
2. For files, upload first and work with returned file IDs.
3. Prefer one file modality per request until the exact model/API combination has been validated. Do not infer understanding from a successful upload.
4. For generated images or 3D assets, fetch content through the files API.
5. For retrieval, pick the embeddings model first, then batch requests sensibly.
6. If the user is actually building LangChain RAG, switch to `langchain-gigachat`.
7. Prefer the simplest smoke-covered single-file or embeddings pattern before expanding to more complex workflows.

## Read these references as needed

- For file lifecycle and multimodal notes: `references/files.md`
- For embeddings usage and retrieval notes: `references/embeddings.md`

## Default output

- use one-modality-per-request as a conservative default; do not claim that upload-only smoke checks prove a platform-wide modality restriction
- use smoke-covered single-file or multi-image patterns before suggesting broader multimodal behavior
- separate file lifecycle guidance from embeddings guidance
