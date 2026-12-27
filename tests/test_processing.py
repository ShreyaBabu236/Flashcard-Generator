import unittest

from src.services.flashcard_generator import generate_flashcards
from src.services.text_processor import process_text


def run(text):
    result = process_text(text)
    return result, generate_flashcards(result.sentences)


class ProcessingTests(unittest.TestCase):
    def test_sentence_is_not_cut_as_heading(self):
        text = "Computer networks allow a user to share files."
        self.assertEqual(run(text)[0].sentences, [text])

    def test_question_grammar(self):
        cases = {
            "TCP uses acknowledgements to confirm delivery.": "What does TCP use?",
            "Routers are devices that forward packets between networks.": "What are routers?",
            "DNS server is a system that maps names to addresses.": "What is DNS server?",
        }
        for text, question in cases.items():
            self.assertEqual(run(text)[1][0]["question"], question)

    def test_wrapped_line_is_rejoined(self):
        _, cards = run("An operating system manages the hardware and\nsoftware resources of a computer.")
        self.assertTrue(cards[0]["answer"].endswith("resources of a computer."))

    def test_heading_is_separated(self):
        result, _ = run("Deadlock Conditions\nMutual exclusion is a condition where one process holds a resource.")
        self.assertEqual(result.headings, ["Deadlock Conditions"])
        self.assertTrue(result.sentences[0].startswith("Mutual"))
    def test_conditional_sentence_makes_no_card(self):
        _, cards = run("If Derived is a subtype of Base, code expecting Base should accept Derived.")
        self.assertEqual(cards, [])


if __name__ == "__main__":
    unittest.main()
