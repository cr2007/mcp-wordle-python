"""MCP server with one tool that returns the NYT Wordle solution for a date."""

from datetime import date, timedelta
from typing import TypedDict

import httpx
from fastmcp import FastMCP
from fastmcp.exceptions import ToolError

WORDLE_LAUNCH_DATE = date(2021, 5, 19)
MAX_DAYS_IN_FUTURE = 23
WORDLE_API_URL = "https://www.nytimes.com/svc/wordle/v2/{date}.json"
REQUEST_TIMEOUT_SECONDS = 10

mcp = FastMCP("WordleMCP")


class WordleAPIData(TypedDict):
    """One puzzle, as the NYT Wordle API returns it."""

    id: int
    solution: str
    print_date: str
    days_since_launch: int
    editor: str


async def _fetch_wordle_data(target_date: date) -> WordleAPIData:
    """Get the puzzle for one date from the NYT Wordle API.

    :param target_date: The puzzle date.
    :returns: The puzzle, as :class:`WordleAPIData`.
    :raises ToolError: If the API does not reply with HTTP 200.
    """
    # Step 1: Request the puzzle.
    url = WORDLE_API_URL.format(date=target_date.isoformat())
    async with httpx.AsyncClient() as client:
        response = await client.get(url, timeout=REQUEST_TIMEOUT_SECONDS)

    # Step 2: Reject error replies, such as 404 for a date with no puzzle.
    if response.status_code != 200:
        raise ToolError(
            f"NYT Wordle API returned HTTP {response.status_code} for {target_date}."
        )
    return response.json()


@mcp.tool(annotations={"readOnlyHint": True})
async def get_wordle_solution(target_date: str | None = None) -> WordleAPIData:
    """Get the Wordle solution for a date from 2021-05-19 up to 23 days ahead.

    Pass the user's local date. The default is the server's date, which is
    UTC in Docker.

    :param target_date: The date as YYYY-MM-DD. Defaults to the server's date.
    :returns: The solution, puzzle id, print date, days since launch and editor.
    :raises ToolError: If the date is out of range or the API has no puzzle.
    """
    # Step 1: Parse the date, or use the server's date.
    today = date.today()
    requested_date = today if target_date is None else date.fromisoformat(target_date)

    # Step 2: Reject dates that the API cannot have.
    latest_date = today + timedelta(days=MAX_DAYS_IN_FUTURE)
    if not WORDLE_LAUNCH_DATE <= requested_date <= latest_date:
        raise ToolError(
            f"No Wordle for {requested_date}. "
            f"Use a date from {WORDLE_LAUNCH_DATE} to {latest_date}."
        )

    # Step 3: Fetch the puzzle.
    return await _fetch_wordle_data(requested_date)


if __name__ == "__main__":
    mcp.run()
