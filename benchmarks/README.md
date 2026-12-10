# Benchmarks

This directory holds the retrieval golden set used by the CI and nightly gates.
The benchmark harness itself is the `okfoo bench` command (see
[`docs/PERFORMANCE.md`](../docs/PERFORMANCE.md)).

## Golden set format

```json
{
  "k": 5,
  "cases": [
    {"query": "how do I validate a bundle", "expected_docs": ["docs/CLI.md"]}
  ]
}
```

`expected_docs` are concept paths relative to the bundle root (`.okf/knowledge`),
without the generated `.md` suffix. A case with an empty `expected_docs` list is
a negative query.

## Golden sets

- `golden_self.json` — lexical/self-bundle regression queries (every push).
- `golden_semantic.json` — natural-language queries for the weekly ONNX
  semantic gate.

## Running

```bash
# every push (lexical gate)
okfoo eval --golden benchmarks/golden_self.json \
  --min-recall 0.9 --min-mrr 0.9 --min-ndcg 0.85

# nightly (lexical + hybrid, offline hash embeddings)
okfoo vector index --embedder hash
okfoo eval --golden benchmarks/golden_self.json \
  --strategies lexical,hybrid --embedder hash \
  --min-recall 0.85 --min-mrr 0.85 --min-ndcg 0.8

# weekly semantic gate (ONNX MiniLM)
okfoo vector index --embedder onnx
okfoo eval --golden benchmarks/golden_semantic.json \
  --strategies semantic,hybrid --embedder onnx \
  --min-recall 0.85 --min-mrr 0.75 --min-ndcg 0.75

# performance baseline
okfoo bench --runs 5
```

`benchmarks/` is excluded from bundle generation, so the golden file itself
does not pollute search results.
