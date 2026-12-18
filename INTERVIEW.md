# CodeLens AI · portfolio guide

## Résumé options

- Built a local Python code assistant with FastAPI, AST extraction, MiniLM embeddings and Qwen, returning explanations with file and line citations.
- Implemented cosine similarity and evaluated retrieval on a four-function sample. Semantic search ranked the expected function first for 11 of 12 labeled queries versus 4 of 12 for literal matching.

## Three-minute demo

1. Show /stats. Explain why two files contain four functions.
2. Compare a keyword search for cost with the question “Where is the cost calculated?” Expand the cited code.
3. Ask about weather and explain why the model call is skipped.
4. Run python evaluate.py. Show where the discount query fails and explain what you would test next.

## Interview practice

**Why use two models?** MiniLM turns code and questions into comparable vectors. Qwen uses the retrieved text to write an explanation. The citation comes from stored metadata.

**What did you cache?** Across builds, a SHA-256 key reuses vectors for unchanged function text. Within a process, Python caches the tokenizer and model session. A fresh CLI process still pays startup cost.

**Why is a source citation insufficient?** It points to the input. A wrong retrieval or an unsupported inference can still give a misleading answer. Check retrieval and answer faithfulness separately.

**How would you scale?** Measure concurrent request latency and memory. Exact scoring costs O(ND) plus sorting. Compare an approximate index with exact search on a larger labeled sample, tracking recall, latency and memory.

**What did you personally implement?** Describe your cosine function, file filtering, chunk traversal, threshold, /stats and Recall@2. Explain the mentor-assisted scaffolding and how you verified it.

## Final exercise

Add a phrase that should find apply_discount and one unrelated question to CASES in evaluate.py. Write down the expected labels before running it. Explain any regression and keep the original benchmark numbers labeled separately.
