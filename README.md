# Document Q&A Assistant

A small **beginner Python learning project** about finding an answer and showing where it came from. It uses fictional software testing policy examples.

Start with the simple offline version. No API key, packages, AI model, or internet connection is needed. This is AI-assisted study code, not claimed professional AI engineering experience.

## 1. Run your first example

Download or clone the repository, open its folder in VS Code, and open a terminal:

```powershell
py -3 beginner.py
```

If you do not have the Windows Python launcher, use `python beginner.py`.

Type a question when asked:

```text
Ask a question: How long are test logs retained?
Answer: Test logs are retained for 30 days.
Source: testing.txt
```

Try these questions by running the same command again:

| Type this question | Result |
| --- | --- |
| When do password reset links expire? | 15 minutes, accounts.txt |
| What does the release checklist require? | Smoke tests and a rollback plan, release.txt |
| What is the refund policy? | I could not find the answer. |

## 2. What is happening?

Think of a small help desk with three cards. Each card has a topic, an answer and a source file. You find the card whose topic appears in your question.

```text
Your question --> Check stored topics --> Show answer and source
                                   |
                                   +--> No match: say you don't know
```

The first version stores those cards in a Python dictionary. It is a **rule-based lookup**, not an LLM or true RAG, and it does not read the original files automatically. The stored answers are based on the fictional documents in the `documents/` folder.

## 3. Learn the code in [beginner.py](beginner.py)

| Code | In simple words |
| --- | --- |
| `documents = {...}` | Store the three topics and their answer/source details in a dictionary. |
| `question = input("Ask a question: ").lower()` | Let the user type; save the question in lowercase so capitalization does not affect matching. |
| `found = False` | Start with no match. |
| `for topic in documents:` | Check each topic in the dictionary, one at a time. |
| `if topic in question:` | Check whether the topic's words appear in the question. |
| `print("Answer:", documents[topic]["answer"])` | Use the matching topic to get and print its stored answer. |
| `print("Source:", documents[topic]["source"])` | Tell the user which example document the answer came from. |
| `found = True` | Record that an answer was found. |
| `break` | Stop the loop so only the first matching topic is shown. |
| `if not found:` | If none matched, print an honest missing-answer message. |

Example: you type **How long are TEST LOGS retained?**. Python lowers it to **how long are test logs retained?**. Then the loop finds "test logs" inside the question and prints the answer from that dictionary entry.

### Your first practice task

Add a fourth topic to the dictionary:

```python
"administrator accounts": {
    "answer": "Multi-factor authentication is required.",
    "source": "accounts.txt"
}
```

Put it inside the dictionary and separate it from the previous entry with a comma. Run the program and ask "What is required for administrator accounts?". Check the answer in `documents/accounts.txt`.

## 4. What can I explain in an interview?

- **What did the program do?** It used a dictionary and a loop to return information based on keyword matching.
- **Is this AI?** No. This is a simple offline practice step toward document Q&A. It does not call a model.
- **Why show a source?** So users can check where the information came from.
- **What are its limits?** Exact keywords can miss paraphrases or match the wrong question. The data are small and manually prepared.

Personally run the examples and make the practice change before presenting the project. Explain your own extension honestly.

## 5. Learn the more advanced version later

When you understand dictionaries, conditions, loops and functions, move to [ADVANCED.md](ADVANCED.md). The existing `app.py` reads files, splits text, retrieves matching paragraphs and validates source quotes. It also has an optional free-only OpenRouter LLM path. The live API path was not executed, but the previous 15 automated tests passed with offline and mocked API checks.

```powershell
py -3 app.py "How long are test logs retained?"
py -3 -m unittest -v
```

No charge or key is required for the beginner or offline advanced examples.
