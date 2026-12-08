# ADR 0002: Embedding model

Status: accepted (provisional; revisit when the corpus grows)

## Context
SovereignAI needs bilingual (English and Arabic) retrieval that fits in a 4 GB WSL
budget shared with an LLM, PostgreSQL and the gateway. Acceptance thresholds were frozen in
`evaluation/README.md` before any model was measured: recall@3 >= 0.90 on same-language and
cross-lingual questions.

## Options measured (24 answerable questions, 12 documents, CPU, ONNX via fastembed)
| Model | Dim | Recall@1 | Recall@3 (same / cross) | MRR | ms per text | Peak RSS |
|---|---|---|---|---|---|---|
| paraphrase-multilingual-MiniLM-L12-v2 (Apache-2.0) | 384 | 0.92 | 1.00 / 1.00 | 0.96 | 25.7 | 689 MiB |
| Qwen3-Embedding-0.6B-Q, no instruction (Apache-2.0) | 1024 | 0.92 | 1.00 / 1.00 | 0.96 | 546.1 | 1778 MiB |
| Qwen3-Embedding-0.6B-Q, with instruction | 1024 | 0.96 | 1.00 / 1.00 | 0.98 | not recorded here | not recorded here |

The speed and memory figures for the instruction run are in its results JSON.
Excluded before measuring: embeddinggemma-300m (Gemma Terms of Use, not Apache or MIT) and
multilingual-e5-large (about 2.2 GB, too heavy for the budget). multilingual-e5-small and
potion-multilingual-128M were not run because MiniLM already passes the frozen threshold.

## Decision
Use **paraphrase-multilingual-MiniLM-L12-v2** as the default embedding model.

## Why
- It passes the frozen threshold, and the quality difference to Qwen3-Q is one question
  out of 24, which this test cannot distinguish from noise.
- It is about 21 times faster (against the no-instruction run) and uses about 1.1 GB less memory.

## Consequences and limits
- **Hard input limit: the tokenizer truncates at 128 tokens (right side).** Measured: text
  after the limit does not change the vector (cosine 1.0000 on a 640-word input). Our documents are
  at most 58 tokens. Phase 3 chunking must keep chunks under the limit (target 100 tokens or fewer)
  and must count tokens with the model's tokenizer rather than words, because Arabic and English
  differ. Chunks over the limit must be split or rejected, not embedded silently.
- The artifact run is the quantized ONNX conversion hosted by Qdrant, not the original float model.
  File checksums are recorded in `docs/models/checksums.txt`.
- The test is small and synthetic: 12 documents, 24 questions, one question moves recall@1 by
  about 4 points. It does not show how either model behaves on large or noisy corpora.
- Every vector table stores the model name and dimension. Changing model means re-embedding all
  documents; vectors from two models must never be mixed.
- Qwen3-Embedding-0.6B-Q is the documented alternative if long chunks are ever required
  (it read text past the point where MiniLM stops), at the cost above.
