# Document Q&A: a tiny offline keyword-matching demo.
# Each topic has an answer and the name of its sample source file.
documents = {
    "test logs": {
        "answer": "Test logs are retained for 30 days.",
        "source": "testing.txt"
    },
    "password reset": {
        "answer": "Password reset links expire after 15 minutes.",
        "source": "accounts.txt"
    },
    "release checklist": {
        "answer": "The release checklist requires passing smoke tests and an approved rollback plan.",
        "source": "release.txt"
    }
}

question = input("Ask a question: ").lower()
found = False

for topic in documents:
    if topic in question:
        print("Answer:", documents[topic]["answer"])
        print("Source:", documents[topic]["source"])
        found = True
        break

if not found:
    print("Answer: I could not find the answer.")
    print("Source: None")
