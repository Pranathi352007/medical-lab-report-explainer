import unittest

from backend.llm.chat_answer import _find_in_text, _find_parameter, generate_report_answer
from backend.parameter_matching.exact_matching import load_alias_dictionary
from backend.parameter_matching.unit_matching import load_unit_dictionary
from backend.parameter_matching.matching_engine import match_parameter


class ChatMatchingTests(unittest.TestCase):
    def setUp(self):
        self.rows = [{
            "Standard_Name": "Hemoglobin",
            "Final_Status": "Accepted",
            "Value": 13,
            "Unit": "g/dL",
            "Lower_Limit": 12,
            "Upper_Limit": 16,
            "Classification": "Normal",
        }]

    def test_pdf_still_requires_unit(self):
        result = match_parameter("Hb", None, load_alias_dictionary(), load_unit_dictionary())
        self.assertNotEqual(result["Final_Status"], "Accepted")

    def test_chat_exact_and_fuzzy(self):
        for question in ["What is my Hb result?", "What is my Heamoglobin result?"]:
            with self.subTest(question=question):
                self.assertEqual(_find_in_text(question, self.rows)["Standard_Name"], "Hemoglobin")

    def test_follow_up(self):
        history = [{"role": "user", "content": "What is my Hb result?"}]
        self.assertEqual(_find_parameter("Is it normal?", self.rows, history)["Value"], 13)

    def test_unreported_and_unaccepted(self):
        self.assertIsNone(_find_in_text("What is my platelet count?", self.rows))
        self.rows[0]["Final_Status"] = "Manual Review"
        self.assertIsNone(_find_in_text("What is my Hb result?", self.rows))

    def test_unresolved_result_does_not_invent(self):
        answer = generate_report_answer("What is my platelet result?", self.rows, [])
        self.assertEqual(answer["intent"], "clarification")


if __name__ == "__main__":
    unittest.main()
