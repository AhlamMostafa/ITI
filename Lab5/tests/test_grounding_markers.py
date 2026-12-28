import importlib
from types import SimpleNamespace
import unittest
from unittest.mock import MagicMock, patch

from google import genai


_mock_client = MagicMock()
with (
    patch("dotenv.load_dotenv"),
    patch("os.getenv", return_value=None),
    patch.object(genai, "Client", return_value=_mock_client),
):
    rag_service = importlib.import_module("services.rag_service")


class GroundingMarkerTests(unittest.TestCase):
    source_names = ["Assembly Section 1", "Assembly Section 2"]

    def ask_with_response(self, response_text):
        citations = [
            SimpleNamespace(type="file_citation", file_name="Assembly Section 2"),
            SimpleNamespace(type="file_citation", file_name="Assembly Section 1"),
            SimpleNamespace(type="file_citation", file_name="Assembly Section 2"),
        ]
        response = SimpleNamespace(
            steps=[
                SimpleNamespace(
                    type="model_output",
                    content=[
                        SimpleNamespace(
                            type="text",
                            text=response_text,
                            annotations=citations,
                        )
                    ],
                )
            ]
        )

        with patch.object(
            rag_service.client.interactions,
            "create",
            return_value=response,
        ):
            return rag_service.ask_question("test question", [])

    def test_document_marker_is_removed_and_sources_are_preserved(self):
        answer, sources = self.ask_with_response(
            "GROUNDING:DOCUMENT\nDocument-supported answer."
        )

        self.assertEqual(answer, "Document-supported answer.")
        self.assertEqual(sources, self.source_names)

    def test_mixed_marker_is_removed_and_sources_are_preserved(self):
        answer, sources = self.ask_with_response(
            "GROUNDING:MIXED\nMixed answer."
        )

        self.assertEqual(answer, "Mixed answer.")
        self.assertEqual(sources, self.source_names)

    def test_general_marker_is_removed_and_sources_are_hidden(self):
        answer, sources = self.ask_with_response(
            "GROUNDING:GENERAL\nGeneral-knowledge answer."
        )

        self.assertEqual(answer, "General-knowledge answer.")
        self.assertEqual(sources, [])

    def test_missing_marker_preserves_answer_and_sources(self):
        original_answer = "Answer without a grounding marker."

        answer, sources = self.ask_with_response(original_answer)

        self.assertEqual(answer, original_answer)
        self.assertEqual(sources, self.source_names)

    def test_invalid_marker_preserves_answer_and_sources(self):
        original_answer = "GROUNDING:UNKNOWN\nAnswer with an invalid marker."

        answer, sources = self.ask_with_response(original_answer)

        self.assertEqual(answer, original_answer)
        self.assertEqual(sources, self.source_names)


if __name__ == "__main__":
    unittest.main()
