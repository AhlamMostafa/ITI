
from types import SimpleNamespace

import pytest

import src.gemini_service as gemini_service


def create_mock_response(
    text="GROUNDING:DOCUMENT\nTest answer.",
    sources=None
):
    """Create a mock Gemini response with usage and citations."""

    chunks = []

    for source in sources or []:
        chunks.append(
            SimpleNamespace(
                retrieved_context=SimpleNamespace(
                    title=source
                )
            )
        )

    candidate = SimpleNamespace(
        grounding_metadata=SimpleNamespace(
            grounding_chunks=chunks
        )
    )

    return SimpleNamespace(
        text=text,
        usage_metadata=SimpleNamespace(),
        candidates=[candidate]
    )


def test_ask_question_success(monkeypatch):
    mock_response = create_mock_response(
        sources=["academic_policies.txt"]
    )

    captured = {}

    def mock_generate_content(**kwargs):
        captured.update(kwargs)
        return mock_response

    mock_client = SimpleNamespace(
        models=SimpleNamespace(
            generate_content=mock_generate_content
        )
    )

    monkeypatch.setattr(
        gemini_service,
        "get_gemini_client",
        lambda: mock_client
    )

    monkeypatch.setattr(
        gemini_service,
        "STORE_NAME",
        "fileSearchStores/test-store"
    )

    monkeypatch.setattr(
        gemini_service,
        "extract_usage",
        lambda response: {
            "input_tokens": 10,
            "output_tokens": 20,
            "thoughts_tokens": 0,
            "total_tokens": 30
        }
    )

    logged_data = {}

    def mock_log_usage(model, usage):
        logged_data["model"] = model
        logged_data["usage"] = usage

    monkeypatch.setattr(
        gemini_service,
        "log_usage",
        mock_log_usage
    )

    result = gemini_service.ask_question(
        "What is the attendance policy?",
        []
    )

    assert result["answer"] == "Test answer."
    assert result["grounding"] == "GROUNDING:DOCUMENT"
    assert result["sources"] == ["academic_policies.txt"]

    assert captured["model"] == gemini_service.MODEL_NAME
    assert "What is the attendance policy?" in captured["contents"]

    file_search = captured["config"].tools[0].file_search

    assert file_search.file_search_store_names == [
        "fileSearchStores/test-store"
    ]

    assert logged_data["model"] == gemini_service.MODEL_NAME
    assert logged_data["usage"]["total_tokens"] == 30


def test_ask_question_includes_conversation_history(monkeypatch):
    captured = {}

    mock_client = SimpleNamespace(
        models=SimpleNamespace(
            generate_content=lambda **kwargs: (
                captured.update(kwargs)
                or create_mock_response()
            )
        )
    )

    monkeypatch.setattr(
        gemini_service,
        "get_gemini_client",
        lambda: mock_client
    )

    monkeypatch.setattr(
        gemini_service,
        "STORE_NAME",
        "fileSearchStores/test-store"
    )

    monkeypatch.setattr(
        gemini_service,
        "extract_usage",
        lambda response: {
            "input_tokens": 1,
            "output_tokens": 1,
            "thoughts_tokens": 0,
            "total_tokens": 2
        }
    )

    monkeypatch.setattr(
        gemini_service,
        "log_usage",
        lambda model, usage: None
    )

    history = [
        {"role": "user", "content": "What is CS101?"},
        {"role": "assistant", "content": "It is a programming course."}
    ]

    gemini_service.ask_question(
        "Tell me more about it.",
        history
    )

    prompt = captured["contents"]

    assert "What is CS101?" in prompt
    assert "It is a programming course." in prompt
    assert "Tell me more about it." in prompt


def test_ask_question_does_not_log_failed_request(monkeypatch):
    def mock_generate_content(**kwargs):
        raise RuntimeError("Gemini API error")

    mock_client = SimpleNamespace(
        models=SimpleNamespace(
            generate_content=mock_generate_content
        )
    )

    monkeypatch.setattr(
        gemini_service,
        "get_gemini_client",
        lambda: mock_client
    )

    monkeypatch.setattr(
        gemini_service,
        "STORE_NAME",
        "fileSearchStores/test-store"
    )

    logged = []

    monkeypatch.setattr(
        gemini_service,
        "log_usage",
        lambda model, usage: logged.append(usage)
    )

    with pytest.raises(RuntimeError, match="Gemini API error"):
        gemini_service.ask_question("Hello Gemini")

    assert logged == []


def test_ask_question_executes_student_average_tool(monkeypatch):
    function_call = SimpleNamespace(
        name="calculate_student_average",
        args={"student_id": "STU001"},
        id="call-1"
    )

    first_response = SimpleNamespace(
        text=None,
        usage_metadata=SimpleNamespace(),
        candidates=[
            SimpleNamespace(
                content=SimpleNamespace(
                    parts=[
                        SimpleNamespace(
                            function_call=function_call
                        )
                    ]
                ),
                grounding_metadata=SimpleNamespace(
                    grounding_chunks=[]
                )
            )
        ]
    )

    final_response = create_mock_response(
        text="GROUNDING:DOCUMENT\nYour average is 81.5.",
        sources=[]
    )

    captured = []

    def mock_generate_content(**kwargs):
        captured.append(kwargs)

        if len(captured) == 1:
            return first_response

        return final_response

    mock_client = SimpleNamespace(
        models=SimpleNamespace(
            generate_content=mock_generate_content
        )
    )

    monkeypatch.setattr(
        gemini_service,
        "get_gemini_client",
        lambda: mock_client
    )

    monkeypatch.setattr(
        gemini_service,
        "STORE_NAME",
        "fileSearchStores/test-store"
    )

    monkeypatch.setattr(
        gemini_service,
        "extract_usage",
        lambda response: {
            "input_tokens": 1,
            "output_tokens": 1,
            "thoughts_tokens": 0,
            "total_tokens": 2
        }
    )

    monkeypatch.setattr(
        gemini_service,
        "log_usage",
        lambda model, usage: None
    )

    result = gemini_service.ask_question(
        "What is my average?",
        current_student_id="STU001"
    )

    assert result["tool_used"] is True
    assert result["tool_type"] == "student"
    assert result["answer"] == "Your average is 81.5."
    assert result["grounding"] is None
    assert result["sources"] == []
    assert len(captured) == 2
    assert captured[1]["contents"][2].role == "user"
    assert captured[1]["config"].tools is None


def test_ask_question_executes_instructor_course_tool(monkeypatch):
    function_call = SimpleNamespace(
        name="analyze_course_results",
        args={"course_id": "CS101"},
        id="call-instructor-1"
    )

    first_response = SimpleNamespace(
        text=None,
        usage_metadata=SimpleNamespace(),
        candidates=[
            SimpleNamespace(
                content=SimpleNamespace(
                    parts=[
                        SimpleNamespace(
                            function_call=function_call
                        )
                    ]
                ),
                grounding_metadata=SimpleNamespace(
                    grounding_chunks=[]
                )
            )
        ]
    )

    final_response = create_mock_response(
        text="GROUNDING:DOCUMENT\nCS101 average is 81.5.",
        sources=[]
    )

    captured = []

    def mock_generate_content(**kwargs):
        captured.append(kwargs)

        if len(captured) == 1:
            return first_response

        return final_response

    mock_client = SimpleNamespace(
        models=SimpleNamespace(
            generate_content=mock_generate_content
        )
    )

    monkeypatch.setattr(
        gemini_service,
        "get_gemini_client",
        lambda: mock_client
    )

    monkeypatch.setattr(
        gemini_service,
        "STORE_NAME",
        "fileSearchStores/test-store"
    )

    monkeypatch.setattr(
        gemini_service,
        "extract_usage",
        lambda response: {
            "input_tokens": 1,
            "output_tokens": 1,
            "thoughts_tokens": 0,
            "total_tokens": 2
        }
    )

    monkeypatch.setattr(
        gemini_service,
        "log_usage",
        lambda model, usage: None
    )

    result = gemini_service.ask_question(
        "Analyze CS101",
        current_role="instructor",
        current_instructor_id="INS001"
    )

    assert result["tool_used"] is True
    assert result["tool_type"] == "instructor"
    assert result["answer"] == "CS101 average is 81.5."
    assert result["grounding"] is None
    assert len(captured) == 2
    assert captured[1]["contents"][2].role == "user"
    assert captured[1]["config"].tools is None


def test_student_role_cannot_register_instructor_tool(monkeypatch):
    captured = {}

    mock_client = SimpleNamespace(
        models=SimpleNamespace(
            generate_content=lambda **kwargs: (
                captured.update(kwargs)
                or create_mock_response(
                    text="GROUNDING:NOT_FOUND\nUnavailable.",
                    sources=[]
                )
            )
        )
    )

    monkeypatch.setattr(
        gemini_service,
        "get_gemini_client",
        lambda: mock_client
    )

    monkeypatch.setattr(
        gemini_service,
        "STORE_NAME",
        "fileSearchStores/test-store"
    )

    monkeypatch.setattr(
        gemini_service,
        "extract_usage",
        lambda response: {
            "input_tokens": 1,
            "output_tokens": 1,
            "thoughts_tokens": 0,
            "total_tokens": 2
        }
    )

    monkeypatch.setattr(
        gemini_service,
        "log_usage",
        lambda model, usage: None
    )

    gemini_service.ask_question(
        "Analyze CS101",
        current_role="student",
        current_instructor_id="INS001"
    )

    declarations = []

    for tool in captured["config"].tools:
        declarations.extend(
            getattr(tool, "function_declarations", None) or []
        )

    assert "analyze_course_results" not in {
        declaration.name for declaration in declarations
    }


def test_ask_question_without_store(monkeypatch):
    monkeypatch.setattr(
        gemini_service,
        "STORE_NAME",
        None
    )

    with pytest.raises(
        RuntimeError,
        match="GEMINI_FILE_SEARCH_STORE is not configured"
    ):
        gemini_service.ask_question("Hello Gemini")


def test_ask_question_rejects_answer_without_sources(monkeypatch):
    mock_response = create_mock_response(
        text="GROUNDING:DOCUMENT\nUnsupported answer.",
        sources=[]
    )

    mock_client = SimpleNamespace(
        models=SimpleNamespace(
            generate_content=lambda **kwargs: mock_response
        )
    )

    monkeypatch.setattr(
        gemini_service,
        "get_gemini_client",
        lambda: mock_client
    )

    monkeypatch.setattr(
        gemini_service,
        "STORE_NAME",
        "fileSearchStores/test-store"
    )

    monkeypatch.setattr(
        gemini_service,
        "extract_usage",
        lambda response: {
            "input_tokens": 1,
            "output_tokens": 1,
            "thoughts_tokens": 0,
            "total_tokens": 2
        }
    )

    monkeypatch.setattr(
        gemini_service,
        "log_usage",
        lambda model, usage: None
    )

    result = gemini_service.ask_question("What is the policy?")

    assert result["grounding"] == "GROUNDING:NOT_FOUND"
    assert result["answer"] == gemini_service.NOT_FOUND_MESSAGE_EN
    assert result["sources"] == []


def test_extract_sources():
    response = create_mock_response(
        sources=[
            "academic_policies.txt",
            "student_faq.txt",
            "academic_policies.txt"
        ]
    )

    result = gemini_service.extract_sources(response)

    assert result == [
        "academic_policies.txt",
        "student_faq.txt"
    ]


def test_extract_sources_without_citations():
    response = create_mock_response()

    result = gemini_service.extract_sources(response)

    assert result == []


def test_parse_grounding_document():
    result = gemini_service.parse_grounding(
        "GROUNDING:DOCUMENT\nThe attendance requirement is 75%."
    )

    assert result == {
        "grounding": "GROUNDING:DOCUMENT",
        "answer": "The attendance requirement is 75%."
    }


def test_parse_grounding_partial():
    result = gemini_service.parse_grounding(
        "GROUNDING:PARTIAL\nThe documents support this part of the answer."
    )

    assert result == {
        "grounding": "GROUNDING:PARTIAL",
        "answer": "The documents support this part of the answer."
    }


def test_parse_grounding_not_found():
    result = gemini_service.parse_grounding(
        "GROUNDING:NOT_FOUND\nThe information is unavailable."
    )

    assert result == {
        "grounding": "GROUNDING:NOT_FOUND",
        "answer": "The information is unavailable."
    }


def test_parse_grounding_without_valid_marker():
    result = gemini_service.parse_grounding(
        "Here is an answer without a marker."
    )

    assert result == {
        "grounding": "GROUNDING:NOT_FOUND",
        "answer": gemini_service.NOT_FOUND_MESSAGE_EN
    }


def test_parse_grounding_without_answer():
    result = gemini_service.parse_grounding(
        "GROUNDING:DOCUMENT"
    )

    assert result == {
        "grounding": "GROUNDING:NOT_FOUND",
        "answer": gemini_service.NOT_FOUND_MESSAGE_EN
    }


def test_get_not_found_message_arabic():
    result = gemini_service.get_not_found_message(
        "ما هي سياسة الحضور؟"
    )

    assert result == gemini_service.NOT_FOUND_MESSAGE_AR


def test_get_not_found_message_english():
    result = gemini_service.get_not_found_message(
        "What is the attendance policy?"
    )

    assert result == gemini_service.NOT_FOUND_MESSAGE_EN


def test_get_gemini_client_uses_api_key(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test-api-key")

    captured = {}

    def mock_client(api_key):
        captured["api_key"] = api_key
        return "mock-client"

    monkeypatch.setattr(
        gemini_service.genai,
        "Client",
        mock_client
    )

    result = gemini_service.get_gemini_client()

    assert result == "mock-client"
    assert captured["api_key"] == "test-api-key"


def test_get_gemini_client_without_api_key(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)

    with pytest.raises(
        RuntimeError,
        match="GEMINI_API_KEY is not configured"
    ):
        gemini_service.get_gemini_client()


def test_parse_grounding_empty_response():
    result = gemini_service.parse_grounding("")

    assert result["grounding"] == "GROUNDING:NOT_FOUND"
    assert result["answer"] == gemini_service.NOT_FOUND_MESSAGE_EN
