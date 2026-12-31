"""Offline unit tests: no API keys or network access needed."""
import os
import unittest
from unittest.mock import patch

from app import (ABSTAIN, answer_question, ask_openrouter, load_chunks, retrieve,
                 tokenize, validate_model_output)


class TestDocumentQA(unittest.TestCase):
    def setUp(self):
        self.chunks = load_chunks()

    def test_tokenization(self):
        self.assertEqual(tokenize("What are TEST logs?"), {"test", "logs"})

    def test_chunks_have_unique_sources(self):
        ids = [chunk["id"] for chunk in self.chunks]
        self.assertEqual(len(ids), 7)
        self.assertEqual(len(ids), len(set(ids)))

    def test_retention_question(self):
        result = answer_question("How long are test logs retained?", self.chunks)
        self.assertIn("30 days", result["answer"])
        self.assertEqual(result["source"], "testing.txt#p1")

    def test_password_question(self):
        result = answer_question("When do password reset links expire?", self.chunks)
        self.assertIn("15 minutes", result["answer"])
        self.assertEqual(result["source"], "accounts.txt#p1")

    def test_unrelated_question_abstains(self):
        self.assertEqual(answer_question("What is the refund policy?", self.chunks),
                         {"answer": ABSTAIN, "source": None})

    def test_empty_useful_words(self):
        self.assertEqual(retrieve("What is it?", self.chunks), [])

    def test_valid_exact_quote(self):
        retrieved = retrieve("How long are test logs retained?", self.chunks)
        raw = '{"quote":"Test logs are retained for 30 days.","source":"testing.txt#p1"}'
        self.assertEqual(validate_model_output(raw, retrieved),
                         {"answer": "Test logs are retained for 30 days.",
                          "source": "testing.txt#p1"})

    def test_invented_quote_rejected(self):
        retrieved = retrieve("How long are test logs retained?", self.chunks)
        raw = '{"quote":"Test logs are retained for 90 days.","source":"testing.txt#p1"}'
        self.assertIsNone(validate_model_output(raw, retrieved))

    def test_wrong_source_rejected(self):
        retrieved = retrieve("How long are test logs retained?", self.chunks)
        raw = '{"quote":"Test logs are retained for 30 days.","source":"invented.txt#p1"}'
        self.assertIsNone(validate_model_output(raw, retrieved))

    def test_invalid_model_json_rejected(self):
        self.assertIsNone(validate_model_output("not valid JSON", self.chunks))

    def test_live_mode_uses_validated_response(self):
        raw = '{"quote":"Test logs are retained for 30 days.","source":"testing.txt#p1"}'
        with patch("app.ask_openrouter", return_value=raw) as fake_api:
            result = answer_question("How long are test logs retained?", self.chunks, live=True)
        fake_api.assert_called_once()
        self.assertIn("30 days", result["answer"])

    def test_live_mode_skips_api_without_evidence(self):
        with patch("app.ask_openrouter") as fake_api:
            result = answer_question("What is the refund policy?", self.chunks, live=True)
        fake_api.assert_not_called()
        self.assertIsNone(result["source"])

    def test_paid_or_unmarked_model_blocked_before_request(self):
        with patch.dict(os.environ, {"OPENROUTER_API_KEY": "dummy-for-test",
                                     "OPENROUTER_MODEL": "provider/model"}):
            with patch("app.request.urlopen") as network:
                with self.assertRaisesRegex(RuntimeError, "ending in :free"):
                    ask_openrouter("Question?", self.chunks)
            network.assert_not_called()

    def test_free_model_accepted_and_request_mocked(self):
        with patch.dict(os.environ, {"OPENROUTER_API_KEY": "dummy-for-test",
                                     "OPENROUTER_MODEL": "openrouter/free"}):
            with patch("app.request.urlopen") as network:
                response = network.return_value.__enter__.return_value
                response.read.return_value = (
                    b'{"choices":[{"message":{"content":"mock response"}}]}'
                )
                self.assertEqual(ask_openrouter("Question?", self.chunks), "mock response")
            network.assert_called_once()

    def test_offline_never_calls_api(self):
        with patch("app.ask_openrouter") as fake_api:
            answer_question("How long are test logs retained?", self.chunks)
        fake_api.assert_not_called()


if __name__ == "__main__":
    unittest.main()
