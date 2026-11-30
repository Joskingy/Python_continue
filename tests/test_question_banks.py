import json
import unittest
from pathlib import Path


class QuestionBanksTest(unittest.TestCase):
    def test_playable_question_banks(self):
        topics_dir = Path(__file__).resolve().parents[1] / "topics"
        banks = sorted(topics_dir.glob("*.json"))
        self.assertTrue(banks, f"No question banks found in {topics_dir}")

        for bank in banks:
            with self.subTest(bank=bank.name):
                questions = json.loads(bank.read_text(encoding="utf-8"))["questions"]
                self.assertIsInstance(questions, list)
                self.assertTrue(questions, "Question bank is empty")
                seen = set()

                for number, question in enumerate(questions, start=1):
                    with self.subTest(number=number):
                        self.assertIsInstance(question, dict)
                        prompt = question.get("question")
                        self.assertIsInstance(prompt, str)
                        prompt = prompt.strip()
                        self.assertTrue(prompt, "Question is blank")
                        self.assertNotIn(prompt, seen, f"Duplicate question: {prompt}")
                        seen.add(prompt)

                        options = question.get("options")
                        self.assertIsInstance(options, list, prompt)
                        self.assertEqual(len(options), 3, prompt)
                        for label, option in zip("ABC", options):
                            prefix = f"{label})"
                            self.assertIsInstance(option, str, prompt)
                            self.assertTrue(option.startswith(prefix), prompt)
                            self.assertTrue(option[len(prefix):].strip(), prompt)

                        self.assertIn(question.get("answer"), ("A", "B", "C"), prompt)
