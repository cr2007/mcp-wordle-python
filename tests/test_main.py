"""Regression tests for the Wordle MCP server.

respx mocks every HTTP call, so the suite runs offline. The ``Client``
tests go through the full MCP protocol, in memory.
"""

from datetime import date, timedelta

import pytest
from fastmcp import Client
from fastmcp.exceptions import ToolError
from httpx import Response

from mcp_wordle.main import (
    MAX_DAYS_IN_FUTURE,
    WORDLE_API_URL,
    WORDLE_LAUNCH_DATE,
    get_wordle_solution,
    mcp,
)

PUZZLE = {
    "id": 1234,
    "solution": "CRANE",
    "print_date": "2025-01-01",
    "days_since_launch": 1324,
    "editor": "Tracy Bennett",
}
NOT_FOUND = {"status": "ERROR", "errors": ["Not Found"], "results": []}
TODAY = date.today()


def mock_api(respx_mock, day: date, status: int = 200, body: dict = PUZZLE):
    """Mock the NYT API reply for one date.

    :returns: The respx route, to check if the server called it.
    """
    url = WORDLE_API_URL.format(date=day.isoformat())
    return respx_mock.get(url).mock(return_value=Response(status, json=body))


async def test_client_lists_read_only_tool():
    async with Client(mcp) as client:
        (tool,) = await client.list_tools()

    assert tool.name == "get_wordle_solution"
    assert tool.annotations.read_only_hint is True
    assert "target_date" in tool.input_schema["properties"]


async def test_client_gets_puzzle(respx_mock):
    mock_api(respx_mock, date(2025, 1, 1))

    async with Client(mcp) as client:
        result = await client.call_tool(
            "get_wordle_solution", {"target_date": "2025-01-01"}
        )

    assert result.structured_content == PUZZLE


async def test_client_gets_error_when_api_has_no_puzzle(respx_mock):
    mock_api(respx_mock, date(2025, 1, 1), status=404, body=NOT_FOUND)

    async with Client(mcp) as client:
        with pytest.raises(ToolError, match="HTTP 404"):
            await client.call_tool("get_wordle_solution", {"target_date": "2025-01-01"})


async def test_defaults_to_server_date(respx_mock):
    route = mock_api(respx_mock, TODAY)

    await get_wordle_solution()

    assert route.called


async def test_compact_date_uses_dashed_url(respx_mock):
    route = mock_api(respx_mock, date(2025, 1, 1))

    await get_wordle_solution("20250101")

    assert route.called


@pytest.mark.parametrize(
    "day",
    [WORDLE_LAUNCH_DATE, TODAY + timedelta(days=MAX_DAYS_IN_FUTURE)],
    ids=["launch-day", "last-future-day"],
)
async def test_accepts_first_and_last_dates(respx_mock, day):
    route = mock_api(respx_mock, day)

    await get_wordle_solution(day.isoformat())

    assert route.called


@pytest.mark.parametrize(
    "day",
    [
        WORDLE_LAUNCH_DATE - timedelta(days=1),
        TODAY + timedelta(days=MAX_DAYS_IN_FUTURE + 1),
    ],
    ids=["before-launch", "past-last-day"],
)
async def test_rejects_dates_out_of_range(respx_mock, day):
    # No route is mocked: respx fails the test if the server calls the API.
    with pytest.raises(ToolError, match="No Wordle"):
        await get_wordle_solution(day.isoformat())
