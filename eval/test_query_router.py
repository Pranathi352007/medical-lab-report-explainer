"""Run with: py -m unittest discover -s eval -p test_query_router.py"""
import unittest
from backend.rag.query_router import answer_query

REPORT = [
    {"Standard_Name": "Hemoglobin", "Value": 11, "Unit": "g/dL",
     "Lower_Limit": 12, "Upper_Limit": 16, "Classification": "Low"},
    {"Standard_Name": "WBC", "Value": 7000, "Unit": "/uL",
     "Lower_Limit": 4000, "Upper_Limit": 11000, "Classification": "Normal"},
]

def retrieve(query, top_k):
    return [{"source": "test", "content": "Educational test fixture"}]

def generate(question, report, chunks, history, force_education=False):
    return {"answer": "Educational test answer", "sources": chunks}

class QueryRouterTests(unittest.TestCase):
    def ask(self, q, history=None):
        return answer_query(q, REPORT, history or [], retrieve, generate)

    def test_summary(self):
        self.assertEqual(self.ask("Summarize my report")["intent"], "summary")

    def test_abnormal(self):
        answer = self.ask("Which values are abnormal?")["answer"]
        self.assertIn("Hemoglobin", answer)
        self.assertNotIn("WBC:", answer)

    def test_multiple(self):
        answer = self.ask("Compare my Hb and WBC results")["answer"]
        self.assertIn("Hemoglobin", answer)
        self.assertIn("WBC", answer)

    def test_education(self):
        self.assertEqual(self.ask("What is hemoglobin?")["intent"], "education")

    def test_combined(self):
        self.assertEqual(self.ask("Explain my hemoglobin result")["intent"], "combined")

    def test_missing(self):
        answer = self.ask("What is my platelet count?")["answer"]
        self.assertIn("Not found", answer)

    def test_followup(self):
        answer = self.ask("Explain the second one", [
            {"role": "user", "content": "Compare my Hb and WBC results"}
        ])
        self.assertEqual(answer["intent"], "education")

    def test_spelling(self):
        self.assertIn("Hemoglobin", self.ask("Is my heamoglobin normal?")["answer"])

if __name__ == "__main__":
    unittest.main()
