# CodeLens AI — learning handoff

**V2 milestone 1** — mentor added local folder import, separate project snapshots, switching, manual refresh and batched embeddings. Ten tests passed. Learner exercise: display the selected project name alongside each answer using the selected option. Next consider class method extraction.

**Day 10 demo ready.** See README.md and INTERVIEW.md. Mentor added per-process model reuse, live stats, timing, packaging and demo guide. Nine tests passed, /stats and both answer paths verified. Docker engine unavailable. Learner exercise is adding two fresh benchmark cases and explaining results. Earlier checkpoints below are historical.

**Day 9 complete. Resume at Day 10 packaging.** Learner correctly implemented Recall@2. Keyword 4/12, semantic 11/12. The discount target remained third. All nine tests passed.

**Day 9 checkpoint.** Mentor added evaluate.py. Four sample functions including average_price. Keyword top 1 and top 3 both 4/12. Semantic top 1 11/12, top 3 12/12. Both rejected both unrelated queries. Median 0.39 vs 203 ms in one run. Discount ranked third for “reduce the purchase price”. Next learner task is Recall@2 inside measure(), then Day 10 packaging. This measures retrieval only.

**Resume at Day 9 evaluation.** Day 8 complete. Learner calculated the correct nonempty reuse rate. Mentor fixed division by zero on empty indexes and formatted percentages to two decimals.

**Day 8 update supersedes earlier checkpoints.** Mentor added function-level SHA-256 caching to semantic.py. Manual --build still scans all files and replaces the JSON index. Model version changes invalidate reuse. Nine tests passed. Sample fresh vs unchanged builds took 0.291s vs 0.030s in one run. Learner challenge is reporting percentage of records reusing vectors, including empty index. Next Day 9 evaluation.

**Latest — Day 7 complete. Resume with Day 8 incremental indexing.** Learner implemented GET /stats with distinct paths and empty-list handling. Mentor corrected two response key names and added a missing-index 404. Verified real stats (3 functions, 2 files, 384 dimensions), simulated empty index and both /ask cases after restarting Uvicorn.

**Current checkpoint — Day 7.** Mentor built api.py and index.html, shared ask.explain with CLI, tested live POST /ask for blank, weather and total queries. Local uvicorn on port 8000. Next learner exercise: implement GET /stats to return the number of indexed functions from index.json without running either model. Then Day 8 incremental updates. Entries below are historical.

**Day 6 complete. Resume at Day 7 FastAPI.** Learner wired --show-context correctly but printed only record["name"]. Mentor added print(record["code"]) to display the same multiline source sent to Qwen. Reviewed indexing, temperature, JSON, localhost, ports and argparse.

**Latest checkpoint superseding earlier entries — Day 6.** HNSW introduced conceptually. Exact search remains. Ollama and Qwen2.5-Coder 1.5B installed locally. Mentor added shared retrieve() and ask.py for single-function RAG. Total and weather live checks succeeded, eight tests passed. Next learner exercise is a --show-context flag to display the chosen score and code before generation without a second retrieval. Then Day 7 FastAPI. A citation identifies the input, and incorrect retrieval can still mislead Qwen.

Updated 17 December 2026. **Resume midway through Day 5.** The mentor implemented build_index and rank in semantic.py and verified query-only encoding. The learner's next task is to filter scores below 0.20, keep at most two matches and reuse the empty-results message. Compare cost, weather and discount. The cutoff is experimental. Rebuild with `python semantic.py --build` after edits. The sections below record the Day 4 baseline.

**Update superseding the checkpoint above:** Day 5 CLI exercise complete. The learner used an inclusive threshold and a manual counter to display two results. Weather returned no matches. Cost returned total and item_count. Next explain exact search versus approximate indexing before Day 6. The rank function still returns all candidates.

## Start the next conversation here

Teach me as a programming mentor. I know Python syntax and have limited practical experience. I want to build an SDE portfolio project while learning AI and system design well enough to explain my choices in an interview. Keep the pace brisk. Start with the real search failures below, then help me build a reusable index. Give me one meaningful coding task, hints if needed, and review my changes.

If you have workspace access, read AGENTS.md and inspect the current files before making changes. If you only have this handoff, use the results below to teach the next lesson and ask for the relevant code when reviewing edits. The files and model are local to the original computer.

## How we got here

We started with Codex basics, tokens, context windows, five-hour and weekly allowances, model choice, planning and project structure. The learner cares about efficient usage. We discussed using more reasoning for difficult design decisions and keeping routine work lightweight. Account limits were never verified for this learner.

We explored SDE projects, then narrowed a larger AI knowledge platform to a ten-day code assistant. The goal is to ask a question about a local repository, retrieve relevant functions, and eventually return an explanation backed by file and line citations. Today's CLI returns ranked locations. Answer generation, web UI and deployment are still ahead.

Teaching preferences

- Roughly 20% explanation and 80% building. Skip repeated basic quizzes. Explain unfamiliar Python in the current feature. Give hints before full solutions unless asked to implement.
- Connect each feature to a trade-off, an experiment and an interview explanation. Review actual edits, run checks and distinguish learner work from mentor scaffolding.
- Keep README.md progress and this handoff current. Add important lessons to notes.html in the existing handwritten, doodle-style interactive format with examples, revealable answers and visual experiments. The learner specifically requested a revision notebook. Open it locally in a browser.

## What the learner has done and understood

**Day 1 — keyword search.** The learner made substring search case-insensitive with lowercase copies and enabled the uppercase test. They correctly predicted that `tot` matches `total` and that `prices` appears on four lines. They spotted that `cost` is absent from the sample. This became the motivation for semantic search.

Indexing initially felt abstract. A textbook index and a tiny lookup helped. When banana occurred on lines 1 and 2 and was removed from line 1, the learner correctly said the updated entry should point only to line 2. They also recognized that one edited file only needs its own entries refreshed. We discussed stale entries, fingerprints, new and deleted files, and trading storage and preparation time for faster queries. These ideas still need implementation.

**Day 2 — repository discovery.** The mentor scaffolded recursive traversal. The learner renamed the generator to `source_files` and added a set of supported extensions for Python, JavaScript, TypeScript and Java. We covered `os.walk`, pruning directories, `yield`, suffix checks, skipping unreadable files and relative citations. Keyword search supports all four languages.

**Day 3 — AST chunking.** The mentor supplied the Python parser. With hints, the learner extended the driver to visit nested Python files, unpack each function and print a citation. They initially overwrote the Path with a string from `.as_posix()`, causing `str` to lack `read_text()`. They fixed it by keeping `path` for reading and `relpath` for display. We covered abstract syntax trees, function boundaries, decorators, and translating one-based inclusive line numbers to `lines[start - 1:end]`.

**Day 4 — embeddings.** The learner wrote `cosine_similarity(a, b)` using a dot product, magnitudes, zip, sum and square roots. Their zero-vector guard returns 0 by convention. Mathematically cosine is undefined there. The mentor added a length check because zip silently truncates unequal inputs. The example [1,2,3] vs [4,5,6] scored 0.9746.

The learner asked why login could contain similar numbers to total, how a model associates cost with total, and where distance enters. We explained that training shapes the representation, corresponding coordinates must be compared, and the whole pattern matters. Named axes were teaching aids. Real dimensions usually lack simple labels. Euclidean distance measures the gap between endpoints. Cosine measures direction via dot(a,b) / (length(a) × length(b)). Scaling an arrow by a positive factor leaves cosine unchanged. The notebook has interactive arrows. Revisit this briefly through results. Independent mastery of embeddings and model internals has yet to be demonstrated.

The mentor connected a local pretrained MiniLM model to the learner's cosine function. The model makes vectors, cosine ranks them, and a future language model will use retrieved code to answer. A score is neither a probability nor proof that the code answers the question.

## Running the current project

Windows PowerShell, Python 3.14.6. Run from the project folder.

```powershell
Set-Location D:\Projects\codexfun\codelens
python -m unittest -v
python search.py cost
python chunks.py
python semantic.py "Where is the cost calculated?"
python semantic.py "reduce the purchase price"
python semantic.py "what is the weather today"
```

| File | Current behavior |
|---|---|
| search.py | source_files(root) yields paths. search(query, root=SAMPLE) returns relative path, line number and original text per hit. CLI accepts an optional folder. |
| chunks.py | functions(path) yields name, start, end and code for top-level Python functions including async functions. Methods and nested functions have no separate entries. |
| embeddings.py | Pure Python cosine similarity. |
| semantic.py | encode(texts) produces 384 numbers per input. The CLI batches the question and all sample Python functions, then prints every score in descending order. |
| test_search.py | Six passing keyword and file-discovery tests. Chunking and semantic rankings were checked manually. |
| README.md, AGENTS.md, notes.html | Setup and roadmap, mentoring preferences, revision notebook. The README's Day 1 lab is historical and the skipped test is now enabled. |

Local CPU inference uses Xenova/all-MiniLM-L6-v2, quantized ONNX weights in mini.onnx, tokenizer.json and packages in .deps. These local assets are ignored by Git. README.md has setup commands for another machine. No API key is needed for retrieval. Tokenizers 1.0.0 uses `tokenizer.compile().encode_batch(texts)`. The tokenizer caps inputs at 128 tokens, so long functions can lose context. Masked mean pooling averages token vectors while ignoring padding. Each call to encode loads a session. No persisted vectors or index exist yet.

## Verified results

On 17 December all six tests passed and the three chunks printed with correct source ranges. The mentor ran all five queries below. The learner has yet to discuss the last three results. These are measured cosine scores rounded to four decimals.

| Question | total, cart.py 1–2 | item_count, cart.py 5–6 | apply_discount, checkout/cart.py 1–2 |
|---|---:|---:|---:|
| Where is the cost calculated? | **0.4151** | 0.3379 | 0.2173 |
| How many items are in the cart? | 0.3031 | **0.4426** | 0.1432 |
| number of products | 0.3062 | **0.4421** | 0.0966 |
| reduce the purchase price | 0.2608 | **0.2665** | 0.2426 |
| what is the weather today | **0.0820** | −0.0118 | 0.0316 |

Weather has no relevant result. A cutoff could reject it. The discount query ranks the intended function last. A cutoff alone cannot promote it. Try embedding the function name split into words alongside the source, then compare rankings on several held-out questions. Avoid tuning to one example.

## Remaining roadmap

| Day | Milestone | Evidence of completion |
|---|---|---|
| 5 | Separate indexing from querying. Persist vectors and citations. Explore top-k and abstaining on weak matches. | Restart the process, embed only the new question and rank stored vectors. Compare against the table. |
| 6 | Build retrieval-augmented generation (RAG). Choose a generator with the learner. | Supply retrieved code, cite real paths and lines, and decline unsupported answers. |
| 7 | Add FastAPI and a small web interface. | A question returns inspectable source snippets and citations. |
| 8 | Refresh changed files incrementally and measure latency. | Test added, edited and deleted files. Reuse unchanged vectors and invalidate incompatible model versions. |
| 9 | Compare keyword and semantic retrieval on at least ten labeled questions. | Expand beyond three chunks so top-three success is meaningful. Report top-one accuracy, hits in top three, unrelated-query rejection and latency. |
| 10 | Package the demo, document architecture and prepare for interviews. | Reproducible setup, tests, demo, measured limitations and scaling discussion. Docker was proposed. Hosting is undecided. |

## Day 5 design rationale and original exercise (storage now implemented)

Show how the current script repeats work. With 10,000 unchanged functions and 100 questions, it encodes 1,000,100 inputs. Building once and embedding each query costs 10,100 inputs. Exact ranking still compares against every stored vector. Persisting vectors saves inference work. Faster nearest-neighbor lookup is a separate design choice.

Suggested learner exercise: write a function that turns each chunk into a record containing relative path, name, start, end and code. Keep fields separate so citations can be formatted later. Then batch-encode the code, attach vectors, record model information and save the records. JSON or SQLite is enough to teach persistence at this scale. ChromaDB was discussed earlier and no storage choice is final.

Test a fresh process, an empty repository, an invalid Python file, mismatched vector dimensions and the five queries above. Add regression tests for the learner's math and AST logic. Keep thresholds experimental until there is enough evaluation data.
