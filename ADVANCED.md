# Document Q&A Assistant

A beginner-friendly Python project that finds relevant evidence in a small set of fictional QA documents and answers with a source reference. It demonstrates document retrieval, grounding, LLM API integration and simple reliability tests.

**Learning status:** AI-assisted practice implementation, not professional experience or a production service. The default mode is fully offline and does not use a language model. The optional real LLM mode is implemented, with its output validation tested using mocked responses; no live API call was made.

## What does it do?

A QA engineer asks: "How long are test logs retained?" The tool searches the sample documents, finds a paragraph with those words, and returns the paragraph plus the filename and paragraph number.

If a question asks about something unavailable, it says there is not enough evidence instead of fabricating an answer.

### Architecture

```text
Fictional text files --> paragraph chunks
                               |
Question --> tokenize --> match words --> top 3 relevant chunks
                                                |
                          +---------------------+----------------------+
                          |                                            |
                 Offline: best paragraph                Live: LLM selects exact quote
                          |                                            |
                          |                                  validate quote + source ID
                          +---------------------+----------------------+
                                                |
                                    Answer + source, or abstain
```

This is a small lexical retrieval baseline. The optional LLM path is a basic retrieval-augmented generation (RAG) workflow using exact evidence selection instead of free-form generated summaries.

## Run locally (Windows/VS Code)

Python 3.9+ is sufficient. No pip installation is required.

From this project's directory in PowerShell:

```powershell
py -3 app.py "How long are test logs retained?"
py -3 app.py "When do password reset links expire?"
py -3 app.py "What is the refund policy?"
py -3 -m unittest -v
```

If the Windows Python launcher is unavailable, use `python` instead of `py -3`.

Actual offline output for the first example:

```text
Mode: Offline keyword retrieval
Answer: Test logs are retained for 30 days. They are automatically removed after the retention period.
Source: testing.txt#p1
```

Unsupported question:

```text
Mode: Offline keyword retrieval
Answer: I could not find enough evidence in the documents.
Source: None
```

Other practice questions:

| Ask | Expected evidence |
|---|---|
| When do password reset links expire? | 15 minutes, accounts.txt#p1 |
| What does the release checklist require? | Smoke tests and an approved rollback plan, release.txt#p1 |
| What should a bug report include? | Reproduction steps and expected/actual results and test environment, testing.txt#p2 |
| What is the refund policy? | No answer; no source |

## Optional: use a real LLM

Offline mode is enough to study and demo all retrieval functions. The live mode makes an actual request with the question and retrieved fictional text. Only use it with data you are allowed to send to the model provider, and check the model's availability, limits and pricing yourself. The script blocks any model identifier other than `openrouter/free` or an explicit model ending in `:free` before a network request. The project has not been tested against a live model.

In PowerShell, set environment variables for the current session:

```powershell
$env:OPENROUTER_API_KEY = "your-own-api-key"
$env:OPENROUTER_MODEL = "openrouter/free"
py -3 app.py --live "How long are test logs retained?"
Remove-Item Env:OPENROUTER_API_KEY
Remove-Item Env:OPENROUTER_MODEL
```

OpenRouter's [first request guide](https://learn.openrouter.ai/courses/first-request/make-a-request) documents the free model router; availability and rate limits vary; free models can reject requests or produce unsupported/malformed output. The script does not retry with a paid model. It validates model output locally and fails safely on malformed responses. For the API's HTTP request format and authentication, see [official chat completion docs](https://openrouter.ai/docs/api/api-reference/chat/create-a-chat-completion). Never put a real key in source code, GitHub, screenshots or chat.

### Files

| File | Purpose |
|---|---|
| app.py | Loads documents, retrieves chunks, requests optional LLM output and checks it |
| documents/*.txt | Three fictional documents containing seven paragraphs in total |
| test_app.py | 15 offline unit tests covering retrieval, abstention and citation validation |

## Understand the code, step by step

Imagine an open-book exam. The document is your textbook; a chunk is a paragraph. You first find a relevant paragraph, then quote it and mention where it came from. Doing so is safer than answering from memory.

### 1. Read and split documents

```python
for path in sorted(Path(folder).glob("*.txt")):
    text = path.read_text(encoding="utf-8")
    paragraphs = re.split(r"\n\s*\n", text)
```

- `Path(folder).glob("*.txt")` finds text files.
- `sorted(...)` makes their order consistent.
- `read_text(...)` reads the file into a string.
- `re.split(...)` splits at blank lines so each paragraph becomes one chunk.
- The function stores a dictionary per paragraph, for example `{"id": "testing.txt#p1", "text": "..."}`. The ID is a readable source reference.

### 2. Convert words into sets

```python
words = re.findall(r"[a-z0-9]+", text.lower())
return set(words) - STOP_WORDS
```

- `lower()` makes capital letters irrelevant.
- `re.findall(...)` extracts simple letter/number words.
- `set(words)` removes duplicates. Sets also allow us to find common elements easily.
- Subtract common filler words such as "the" and "is".

Example: "How long are test logs retained?" becomes `{"long", "test", "logs", "retained"}`.

### 3. Retrieve relevant chunks

```python
common = query_words & tokenize(chunk["text"])
similarity = len(common) / len(query_words)
```

The `&` operator finds the intersection between two sets. Here, the relevant paragraph contains three out of the question's four useful distinct words: test, logs and retained.

Coverage score = 3 / 4 = 0.75 (75%). We keep a paragraph if coverage is at least two thirds and at least two words match (unless the query has only one useful word). The scoring function sorts matches highest-first and returns at most three. This score measures word overlap, **not** confidence or probability that an answer is correct.

### 4. Ask an optional model

The API sends a JSON body containing the model name and a two-message conversation. The system instruction asks for an exact quote and source ID; the user message holds the question and retrieved facts.

```python
req = request.Request(
    "https://openrouter.ai/api/v1/chat/completions",
    data=json.dumps(payload).encode("utf-8"),
    headers={"Authorization": f"Bearer {api_key}",
             "Content-Type": "application/json"},
    method="POST"
)
```

- `json.dumps(payload)` turns the dictionary into JSON.
- `.encode("utf-8")` turns that string into bytes for the request.
- `Authorization` authenticates the request with the key stored in your environment.
- `POST` sends the request to the API.
- The actual request uses `urlopen(..., timeout=30)`, then extracts `choices[0]["message"]["content"]` from the returned JSON.

### 5. Check the answer and citation

```python
if source == chunk["id"] and len(quote) >= 5 and quote in chunk["text"]:
    return {"answer": quote, "source": source}
```

The source must be one of the retrieved chunks. The answer must be an actual contiguous quote from that specific chunk. If parsing, source matching or quote checking fails, the assistant abstains. This catches invented evidence and malformed model output, not every possible wrong answer.

## Testing approach

Run `py -3 -m unittest -v` in this folder. Tests exercise:

- deterministic paragraph loading and word normalization
- two known-answer queries and an unsupported query
- missing useful keywords
- valid citation and quoted answer
- invented quote, invented source and invalid JSON
- the optional LLM path using a mock response (no network)
- no external API call when there is insufficient evidence or offline mode is selected
- paid/unmarked model blocked before any network call, accepted free model tested with a mocked HTTP response

All 15 tests passed locally. Mock tests prove that our application handles the chosen responses, not that a particular real model behaves correctly.

## Interview preparation

**What is RAG?** Retrieval-augmented generation uses relevant documents as context at response time, rather than depending only on the model's training data. The live path in this project retrieves context and asks a model to select a real quote.

**How is retrieval implemented?** Simple lowercase keyword matching over paragraph chunks. No embeddings, vector database or model training.

**Why not use embeddings?** This tiny corpus makes keyword search easy to inspect and test. Semantic matching is the next improvement; e.g., "records" and "logs" may mean similar things even with no overlapping words.

**How did you reduce hallucinations?** Require enough lexical overlap, then require the live model to produce an exact quote in a retrieved chunk with a matching source ID. If that fails, abstain. This does not guarantee relevance or detect every false implication.

**What is a mock?** A substitute function that returns a controlled response instead of making a real network call. It makes tests free, predictable and independent of service availability.

**How do you evaluate this?** Use questions with known source paragraphs, test whether retrieval finds the right chunk, separately inspect whether the quoted evidence actually answers the question, and check abstention on unavailable facts. A bigger evaluation set is future work.

**What is a limitation?** Exact lexical matching misses synonyms and can retrieve a misleading passage when unrelated questions share the same keywords. Chunking by paragraphs works only for small, well-formatted files.

**What should you demonstrate yourself before an interview?** Run all three sample queries and tests, then add a fictional policy paragraph and write one test for it. Explain one test that fails when you intentionally change its expected answer. Be honest that this is an AI-assisted study project until you understand and have personally extended it.

## Future improvements

- Use embeddings and similarity search for paraphrased questions.
- Add PDF extraction and a larger, versioned evaluation set.
- Measure retrieval recall and answer correctness separately.
- Add a simple web interface and robust handling of conflicting passages.
