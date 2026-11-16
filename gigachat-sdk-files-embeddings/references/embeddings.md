# Embeddings

Use this file for direct SDK embeddings and retrieval-oriented indexing.

## Default path

1. Pick one embeddings model for the whole index.
2. Batch texts into practical request sizes.
3. Use the same model for query and document embeddings within one index.
4. If the task is LangChain RAG, switch to `langchain-gigachat`.

Status: `smoke-covered`

## Main embeddings models

- `Embeddings`
- `Embeddings-2`
- `EmbeddingsGigaR`
- `GigaEmbeddings-3B-2025-09`

Status: `source-backed`

## Model choice rules

- choose an account-accessible retrieval model (the existing smoke examples use `EmbeddingsGigaR`); confirm its dimension from a real response
- use `Embeddings` when compatibility or simplicity matters more than retrieval quality
- do not mix vectors from different embeddings models inside one vector store

Status: `source-backed`

## Minimal example

```python
from gigachat import GigaChat

with GigaChat() as client:
    result = client.embeddings(
        ["Hello world", "Machine learning is useful"],
        model="EmbeddingsGigaR",
    )
    print(len(result.data[0].embedding))
```

Status: `smoke-covered`

## Practical guidance

- pass the embeddings model to `embeddings(...)`
- batch texts instead of sending one request per short string
- embeddings billing is separate from text generation

Status: `source-backed`

## Retrieval note

Instruction-style prefixes can help query embeddings in some retrieval setups. Apply such prefixes to queries, not to stored documents.

Status: `inference`

## Sources and versions

Baseline 2026-11-16: [SDK 0.2.4](https://pypi.org/project/gigachat/0.2.4/).
Model names and account availability are separate from SDK support. A successful upload
or embedding shape does not establish retrieval quality. Prefix instructions must come
from the selected embedding model's documentation; do not invent generic prefixes.

## Batching guidance

- keep batch sizes practical rather than maximal
- for very large offline jobs, prefer async or batch-oriented processing over synchronous per-document loops

Status: `inference`
