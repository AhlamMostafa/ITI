
import pandas as pd
from types import SimpleNamespace

from src import usage_tracker
from src.usage_tracker import (
    extract_usage,
    log_usage,
    get_usage_logs,
    get_usage_summary,
    calculate_estimated_cost
)


def test_extract_usage_success():
    response = SimpleNamespace(
        usage_metadata=SimpleNamespace(
            prompt_token_count=100,
            candidates_token_count=50,
            thoughts_token_count=25,
            total_token_count=175
        )
    )

    result = extract_usage(response)

    assert result == {
        "input_tokens": 100,
        "output_tokens": 50,
        "thoughts_tokens": 25,
        "total_tokens": 175
    }


def test_extract_usage_with_missing_metadata():
    response = SimpleNamespace(usage_metadata=None)

    result = extract_usage(response)

    assert result == {
        "input_tokens": None,
        "output_tokens": None,
        "thoughts_tokens": 0,
        "total_tokens": None
    }


def test_extract_usage_with_missing_token_values():
    response = SimpleNamespace(
        usage_metadata=SimpleNamespace(
            prompt_token_count=None,
            candidates_token_count=None,
            thoughts_token_count=None,
            total_token_count=None
        )
    )

    result = extract_usage(response)

    assert result == {
        "input_tokens": None,
        "output_tokens": None,
        "thoughts_tokens": 0,
        "total_tokens": None
    }


def test_log_usage_creates_csv_file(tmp_path, monkeypatch):
    monkeypatch.setattr(usage_tracker, "DATA_DIR", tmp_path)
    monkeypatch.setattr(
        usage_tracker,
        "USAGE_LOG_FILE",
        tmp_path / "usage_logs.csv"
    )

    usage = {
        "input_tokens": 100,
        "output_tokens": 50,
        "thoughts_tokens": 20,
        "total_tokens": 170
    }

    result = log_usage("gemini-3.5-flash-lite", usage)

    assert result["model"] == "gemini-3.5-flash-lite"
    assert result["input_tokens"] == 100
    assert result["output_tokens"] == 50
    assert result["thoughts_tokens"] == 20
    assert result["total_tokens"] == 170
    assert "timestamp" in result

    assert (tmp_path / "usage_logs.csv").exists()


def test_log_usage_appends_new_records(tmp_path, monkeypatch):
    monkeypatch.setattr(usage_tracker, "DATA_DIR", tmp_path)
    monkeypatch.setattr(
        usage_tracker,
        "USAGE_LOG_FILE",
        tmp_path / "usage_logs.csv"
    )

    first_usage = {
        "input_tokens": 100,
        "output_tokens": 50,
        "thoughts_tokens": 20,
        "total_tokens": 170
    }

    second_usage = {
        "input_tokens": 200,
        "output_tokens": 80,
        "thoughts_tokens": 30,
        "total_tokens": 310
    }

    log_usage("gemini-3.5-flash-lite", first_usage)
    log_usage("gemini-3.5-flash-lite", second_usage)

    logs = pd.read_csv(tmp_path / "usage_logs.csv")

    assert len(logs) == 2
    assert logs.iloc[0]["total_tokens"] == 170
    assert logs.iloc[1]["total_tokens"] == 310
    assert logs.iloc[0]["thoughts_tokens"] == 20
    assert logs.iloc[1]["thoughts_tokens"] == 30


def test_get_usage_logs_reads_existing_records(tmp_path, monkeypatch):
    log_file = tmp_path / "usage_logs.csv"

    pd.DataFrame([
        {
            "timestamp": "2026-12-29T08:00:00+00:00",
            "model": "gemini-3.5-flash-lite",
            "input_tokens": 100,
            "output_tokens": 50,
            "thoughts_tokens": 20,
            "total_tokens": 170
        }
    ]).to_csv(log_file, index=False)

    monkeypatch.setattr(usage_tracker, "USAGE_LOG_FILE", log_file)

    logs = get_usage_logs()

    assert len(logs) == 1
    assert logs.iloc[0]["model"] == "gemini-3.5-flash-lite"
    assert logs.iloc[0]["thoughts_tokens"] == 20
    assert logs.iloc[0]["total_tokens"] == 170


def test_get_usage_logs_when_file_does_not_exist(tmp_path, monkeypatch):
    log_file = tmp_path / "missing.csv"

    monkeypatch.setattr(usage_tracker, "USAGE_LOG_FILE", log_file)

    logs = get_usage_logs()

    assert logs.empty
    assert list(logs.columns) == usage_tracker.USAGE_COLUMNS


def test_get_usage_summary_calculates_totals(tmp_path, monkeypatch):
    log_file = tmp_path / "usage_logs.csv"

    pd.DataFrame([
        {
            "timestamp": "2026-12-29T08:00:00+00:00",
            "model": "gemini-3.5-flash-lite",
            "input_tokens": 100,
            "output_tokens": 50,
            "thoughts_tokens": 20,
            "total_tokens": 170
        },
        {
            "timestamp": "2026-12-29T08:05:00+00:00",
            "model": "gemini-3.5-flash-lite",
            "input_tokens": 200,
            "output_tokens": 100,
            "thoughts_tokens": 30,
            "total_tokens": 330
        }
    ]).to_csv(log_file, index=False)

    monkeypatch.setattr(usage_tracker, "USAGE_LOG_FILE", log_file)

    summary = get_usage_summary()

    assert summary == {
    "total_requests": 2,
    "input_tokens": 300,
    "output_tokens": 150,
    "thoughts_tokens": 50,
    "total_tokens": 500,
    "estimated_cost_usd": 0.00059,
    "estimated_cost_available": True,
    "unpriced_requests": 0,
    "missing_usage_requests": 0
}


def test_get_usage_summary_when_no_logs(tmp_path, monkeypatch):
    log_file = tmp_path / "missing.csv"

    monkeypatch.setattr(usage_tracker, "USAGE_LOG_FILE", log_file)

    summary = get_usage_summary()

    assert summary == {
    "total_requests": 0,
    "input_tokens": 0,
    "output_tokens": 0,
    "thoughts_tokens": 0,
    "total_tokens": 0,
    "estimated_cost_usd": 0,
    "estimated_cost_available": True,
    "unpriced_requests": 0,
    "missing_usage_requests": 0
}

def test_calculate_estimated_cost():
    usage = {
        "input_tokens": 100_000,
        "output_tokens": 20_000,
        "thoughts_tokens": 5_000
    }

    cost = calculate_estimated_cost(usage)

    assert cost == 0.0925


def test_calculate_estimated_cost_without_thoughts():
    usage = {
        "input_tokens": 100_000,
        "output_tokens": 20_000
    }

    cost = calculate_estimated_cost(usage)

    assert cost == 0.08


def test_calculate_estimated_cost_with_zero_tokens():
    usage = {
        "input_tokens": 0,
        "output_tokens": 0,
        "thoughts_tokens": 0
    }

    cost = calculate_estimated_cost(usage)

    assert cost == 0


def test_calculate_estimated_cost_breakdown():
    usage = {
        "input_tokens": 100_000,
        "output_tokens": 20_000,
        "thoughts_tokens": 5_000
    }

    breakdown = usage_tracker.calculate_estimated_cost_breakdown(
        usage,
        "gemini-3.5-flash-lite"
    )

    assert breakdown == {
        "input_cost_usd": 0.03,
        "output_cost_usd": 0.0625,
        "total_cost_usd": 0.0925,
        "available": True
    }


def test_calculate_estimated_cost_unavailable_for_unknown_model():
    usage = {
        "input_tokens": 100,
        "output_tokens": 50
    }

    cost = calculate_estimated_cost(
        usage,
        "unknown-model"
    )

    assert cost is None


def test_calculate_estimated_cost_unavailable_for_missing_usage():
    usage = {
        "input_tokens": None,
        "output_tokens": 50
    }

    cost = calculate_estimated_cost(
        usage,
        "gemini-3.5-flash-lite"
    )

    assert cost is None


def test_configurable_model_pricing(monkeypatch):
    monkeypatch.setenv(
        "GEMINI_INPUT_PRICE_PER_MILLION",
        "0.12"
    )
    monkeypatch.setenv(
        "GEMINI_OUTPUT_PRICE_PER_MILLION",
        "0.45"
    )

    pricing = usage_tracker.get_model_pricing(
        "gemini-3.5-flash-lite"
    )

    assert pricing == {
        "input_price_per_million": 0.12,
        "output_price_per_million": 0.45
    }

def test_get_usage_summary_includes_estimated_cost():
    logs = pd.DataFrame([
        {
            "timestamp": "2026-12-29T10:00:00+00:00",
            "model": "gemini-3.5-flash-lite",
            "input_tokens": 100_000,
            "output_tokens": 20_000,
            "thoughts_tokens": 5_000,
            "total_tokens": 125_000
        }
    ])

    logs.to_csv(usage_tracker.USAGE_LOG_FILE, index=False)

    summary = get_usage_summary()

    assert summary["estimated_cost_usd"] == 0.0925


def test_get_usage_summary_includes_zero_cost_when_no_logs(tmp_path, monkeypatch):
    monkeypatch.setattr(
        usage_tracker,
        "USAGE_LOG_FILE",
        tmp_path / "empty_usage_logs.csv"
    )

    summary = get_usage_summary()

    assert summary["estimated_cost_usd"] == 0