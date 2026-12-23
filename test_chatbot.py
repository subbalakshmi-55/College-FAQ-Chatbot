"""Focused tests for FAQ data validation and question matching."""

import json
import tempfile
import unittest
from pathlib import Path

from chatbot import FAQChatbot, FAQDataError, FALLBACK_RESPONSE, load_faqs


class FAQChatbotTests(unittest.TestCase):
    def setUp(self) -> None:
        self.chatbot = FAQChatbot()

    def test_matches_question_about_admission(self) -> None:
        answer = self.chatbot.get_answer("How can I apply to the college?")
        self.assertIsNotNone(answer)
        self.assertIn("Applications", answer)

    def test_matches_question_about_scholarships(self) -> None:
        match = self.chatbot.match_question("Can I get financial aid?")
        self.assertIsNotNone(match)
        self.assertEqual(match["category"], "Scholarships")

    def test_empty_question_has_no_match(self) -> None:
        self.assertIsNone(self.chatbot.match_question("   "))
        self.assertIsNone(self.chatbot.get_answer(""))

    def test_unrelated_question_uses_friendly_fallback(self) -> None:
        answer = self.chatbot.get_answer("How is the weather on Mars?")
        self.assertIsNone(answer)
        self.assertIn("couldn't find a suitable answer", FALLBACK_RESPONSE)

    def test_missing_faq_file_has_clear_error(self) -> None:
        with self.assertRaisesRegex(FAQDataError, "File not found"):
            load_faqs("this-faq-file-does-not-exist.json")

    def test_invalid_faq_json_has_clear_error(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            invalid_file = Path(directory) / "faqs.json"
            invalid_file.write_text("{not valid json", encoding="utf-8")
            with self.assertRaisesRegex(FAQDataError, "Invalid JSON"):
                load_faqs(invalid_file)

    def test_invalid_entries_are_skipped_when_valid_faq_exists(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            faq_file = Path(directory) / "faqs.json"
            faq_file.write_text(
                json.dumps(
                    [
                        {"question": "Valid question about library", "answer": "Library answer"},
                        {"question": "", "answer": "Missing question"},
                        "not an FAQ object",
                    ]
                ),
                encoding="utf-8",
            )
            chatbot = FAQChatbot(faq_file)
            self.assertEqual(chatbot.get_answer("Tell me about the library"), "Library answer")

    def test_no_valid_faqs_has_clear_error(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            faq_file = Path(directory) / "faqs.json"
            faq_file.write_text(json.dumps([{"question": "", "answer": ""}]), encoding="utf-8")
            with self.assertRaisesRegex(FAQDataError, "No valid FAQs"):
                FAQChatbot(faq_file)


if __name__ == "__main__":
    unittest.main()
