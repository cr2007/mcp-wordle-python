from datetime import date, timedelta

import pytest
import respx
from fastmcp.exceptions import ToolError
from httpx import Response

from mcp_wordle.main import (
    MAX_DAYS_IN_FUTURE,
    WORDLE_API_URL,
    WORDLE_LAUNCH_DATE,
    _is_date_in_range,
    get_wordle_data,
)

SAMPLE_RESPONSE = {
    "id": 1234,
    "solution": "CRANE",
    "print_date": "2025-01-01",
    "days_since_launch": 1324,
    "editor": "Tracy Bennett",
}


def test_launch_date_is_in_range():
    assert _is_date_in_range(WORDLE_LAUNCH_DATE)


def test_day_before_launch_is_out_of_range():
    assert not _is_date_in_range(WORDLE_LAUNCH_DATE - timedelta(days=1))


def test_max_future_date_is_in_range():
    assert _is_date_in_range(date.today() + timedelta(days=MAX_DAYS_IN_FUTURE))


def test_day_past_max_future_is_out_of_range():
    assert not _is_date_in_range(date.today() + timedelta(days=MAX_DAYS_IN_FUTURE + 1))


@respx.mock
async def test_get_wordle_data_returns_api_response():
    target_date = "2025-01-01"
    route = respx.get(WORDLE_API_URL.format(date=target_date)).mock(
        return_value=Response(200, json=SAMPLE_RESPONSE)
    )

    result = await get_wordle_data(target_date)

    assert route.called
    assert result == SAMPLE_RESPONSE


@respx.mock
async def test_get_wordle_data_defaults_to_today():
    today = date.today().isoformat()
    route = respx.get(WORDLE_API_URL.format(date=today)).mock(
        return_value=Response(200, json=SAMPLE_RESPONSE)
    )

    result = await get_wordle_data()

    assert route.called
    assert result == SAMPLE_RESPONSE


@respx.mock
async def test_get_wordle_data_raises_when_api_has_no_puzzle():
    target_date = "2025-01-01"
    respx.get(WORDLE_API_URL.format(date=target_date)).mock(
        return_value=Response(
            404, json={"status": "ERROR", "errors": ["Not Found"], "results": []}
        )
    )

    with pytest.raises(ToolError):
        await get_wordle_data(target_date)


@respx.mock
async def test_get_wordle_data_uses_iso_date_in_url():
    route = respx.get(WORDLE_API_URL.format(date="2025-01-01")).mock(
        return_value=Response(200, json=SAMPLE_RESPONSE)
    )

    await get_wordle_data("20250101")

    assert route.called


async def test_get_wordle_data_rejects_date_before_launch():
    too_early = (WORDLE_LAUNCH_DATE - timedelta(days=1)).isoformat()

    with pytest.raises(ToolError):
        await get_wordle_data(too_early)


async def test_get_wordle_data_rejects_date_too_far_in_future():
    too_late = (date.today() + timedelta(days=MAX_DAYS_IN_FUTURE + 1)).isoformat()

    with pytest.raises(ToolError):
        await get_wordle_data(too_late)
