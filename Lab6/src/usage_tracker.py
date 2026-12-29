import os
import pandas as pd
from pathlib import Path
from datetime import datetime, timezone
def _token_count(value):
    """Return a valid non-negative token count or None."""

    if isinstance(value, (int, float)) and value >= 0:
        return int(value)

    return None


def extract_usage(response):
    """Extract token usage information from a Gemini response."""

    usage = getattr(response, "usage_metadata", None)

    if usage is None:
        return {
            "input_tokens": None,
            "output_tokens": None,
            "thoughts_tokens": 0,
            "total_tokens": None
        }

    return {
        "input_tokens": _token_count(
            getattr(usage, "prompt_token_count", None)
        ),
        "output_tokens": _token_count(
            getattr(usage, "candidates_token_count", None)
        ),
        "thoughts_tokens": _token_count(
            getattr(usage, "thoughts_token_count", 0)
        ) or 0,
        "total_tokens": _token_count(
            getattr(usage, "total_token_count", None)
        )
    }
DATA_DIR = Path(__file__).resolve().parent.parent / "data"

USAGE_LOG_FILE = DATA_DIR / "usage_logs.csv"

USAGE_COLUMNS = [
    "timestamp",
    "model",
    "input_tokens",
    "output_tokens",
    "thoughts_tokens",
    "total_tokens"
]
# Official Google standard paid-tier pricing for Gemini 3.5 Flash-Lite.
# Environment overrides allow the configured model pricing to be updated.
MODEL_PRICING = {
    "gemini-3.5-flash-lite": {
        "input_price_per_million": 0.30,
        "output_price_per_million": 2.50
    }
}

DEFAULT_MODEL = os.getenv(
    "GEMINI_MODEL",
    "gemini-3.5-flash-lite"
)


def _env_price(name):
    """Read a valid optional price override from the environment."""

    value = os.getenv(name)

    if value is None:
        return None

    try:
        price = float(value)
    except ValueError:
        return None

    return price if price >= 0 else None


def get_model_pricing(model=None):
    """Return input/output prices per million tokens, or None."""

    model = model or DEFAULT_MODEL
    known = MODEL_PRICING.get(model, {})

    input_price = _env_price(
        "GEMINI_INPUT_PRICE_PER_MILLION"
    )
    output_price = _env_price(
        "GEMINI_OUTPUT_PRICE_PER_MILLION"
    )

    input_price = (
        input_price
        if input_price is not None
        else known.get("input_price_per_million")
    )
    output_price = (
        output_price
        if output_price is not None
        else known.get("output_price_per_million")
    )

    if input_price is None or output_price is None:
        return None

    return {
        "input_price_per_million": input_price,
        "output_price_per_million": output_price
    }

def log_usage(model, usage):
    """Save token usage for one Gemini API request."""

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    new_record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "model": model,
        "input_tokens": usage.get("input_tokens"),
        "output_tokens": usage.get("output_tokens"),
        "thoughts_tokens": usage.get("thoughts_tokens", 0),
        "total_tokens": usage.get("total_tokens")
    }

    new_data = pd.DataFrame([new_record], columns=USAGE_COLUMNS)

    if USAGE_LOG_FILE.exists():
        new_data.to_csv(
            USAGE_LOG_FILE,
            mode="a",
            header=False,
            index=False
        )
    else:
        new_data.to_csv(
            USAGE_LOG_FILE,
            index=False
        )

    return new_record

def get_usage_logs():
    """Read all recorded API usage logs."""

    if not USAGE_LOG_FILE.exists():
        return pd.DataFrame(columns=USAGE_COLUMNS)

    logs = pd.read_csv(USAGE_LOG_FILE)

    for column in USAGE_COLUMNS:
        if column not in logs.columns:
            logs[column] = pd.NA

    return logs
def get_usage_summary():
    """Calculate total token usage and estimated cost across all API requests."""

    logs = get_usage_logs()

    if logs.empty:
        summary = {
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
    else:
        token_totals = {}

        for column in (
            "input_tokens",
            "output_tokens",
            "thoughts_tokens",
            "total_tokens"
        ):
            values = pd.to_numeric(
                logs[column],
                errors="coerce"
            )

            token_totals[column] = (
                int(values.sum())
                if values.notna().all()
                else None
            )

        summary = {
            "total_requests": len(logs),
            "input_tokens": token_totals["input_tokens"],
            "output_tokens": token_totals["output_tokens"],
            "thoughts_tokens": token_totals["thoughts_tokens"],
            "total_tokens": token_totals["total_tokens"],
            "estimated_cost_usd": None,
            "estimated_cost_available": True,
            "unpriced_requests": 0,
            "missing_usage_requests": 0
        }

        cost_total = 0.0

        for _, row in logs.iterrows():
            breakdown = calculate_estimated_cost_breakdown(
                row.to_dict(),
                model=row.get("model")
            )

            if breakdown["available"]:
                cost_total += breakdown["total_cost_usd"]
            else:
                summary["estimated_cost_available"] = False
                summary["unpriced_requests"] += 1

            if (
                pd.isna(row.get("input_tokens"))
                or pd.isna(row.get("output_tokens"))
            ):
                summary["missing_usage_requests"] += 1

        if summary["estimated_cost_available"]:
            summary["estimated_cost_usd"] = round(cost_total, 10)

    return summary


def calculate_estimated_cost_breakdown(usage, model=None):
    """Calculate input, output, and total estimated cost in USD."""

    input_tokens = usage.get("input_tokens")
    output_tokens = usage.get("output_tokens")
    thoughts_tokens = usage.get("thoughts_tokens", 0)

    valid_counts = (
        isinstance(input_tokens, (int, float))
        and input_tokens >= 0
        and isinstance(output_tokens, (int, float))
        and output_tokens >= 0
        and isinstance(thoughts_tokens, (int, float))
        and thoughts_tokens >= 0
    )

    pricing = get_model_pricing(model)

    if not valid_counts or pricing is None:
        return {
            "input_cost_usd": None,
            "output_cost_usd": None,
            "total_cost_usd": None,
            "available": False
        }

    input_cost = (
        input_tokens
        * pricing["input_price_per_million"]
        / 1_000_000
    )

    output_cost = (
        (output_tokens + thoughts_tokens)
        * pricing["output_price_per_million"]
        / 1_000_000
    )

    return {
        "input_cost_usd": round(input_cost, 10),
        "output_cost_usd": round(output_cost, 10),
        "total_cost_usd": round(
            input_cost + output_cost,
            10
        ),
        "available": True
    }


def calculate_estimated_cost(usage, model=None):
    """Return total estimated Gemini API cost, or None."""

    return calculate_estimated_cost_breakdown(
        usage,
        model
    )["total_cost_usd"]