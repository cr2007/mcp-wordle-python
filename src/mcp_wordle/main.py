"""
Created on 2025-06-27 23:15:13 Thursday

@author: Chandrashekhar R
"""

from datetime import date, timedelta
from typing import TypedDict

import httpx
from fastmcp import FastMCP
from fastmcp.exceptions import ToolError

mcp = FastMCP("WordleMCP")

WORDLE_LAUNCH_DATE = date(2021, 5, 19)
MAX_DAYS_IN_FUTURE = 23
WORDLE_API_URL = "https://www.nytimes.com/svc/wordle/v2/{date}.json"


class WordleAPIData(TypedDict):
    id:                int
    solution:          str
    print_date:        str
    days_since_launch: int
    editor:            str


def _is_date_in_range(target_date: date) -> bool:
    latest_available = date.today() + timedelta(days=MAX_DAYS_IN_FUTURE)
    return WORDLE_LAUNCH_DATE <= target_date <= latest_available


async def _fetch_wordle_data(target_date: str) -> WordleAPIData:
    url = WORDLE_API_URL.format(date=target_date)

    async with httpx.AsyncClient() as client:
        response = await client.get(url, timeout=10)

    if response.status_code != 200:
        raise ToolError(
            f"NYT Wordle API returned HTTP {response.status_code} for {target_date}."
        )
    return response.json()


@mcp.tool(
    name="get_wordle_solution",
    description=(
        "Fetches the Wordle solution for a date from 2021-05-19 up to "
        "23 days ahead. Pass the user's local date as YYYY-MM-DD: the "
        "default is the server's date, which is UTC in Docker."
    ),
    annotations={"readOnlyHint": True},
)
async def get_wordle_data(target_date: str | None = None) -> WordleAPIData:
    """
    Args:
        target_date: Target date in YYYY-MM-DD format. Defaults to the
            server's date.

    Returns solution, puzzle id, and metadata (editor, days since launch, etc.)
    for the requested date. Raises ToolError if the date falls outside
    2021-05-19 through 23 days from today, or if the NYT API has no puzzle.
    """
    if target_date is None:
        target_date = date.today().isoformat()

    requested_date = date.fromisoformat(target_date)

    if not _is_date_in_range(requested_date):
        raise ToolError("Wordle solution not available for the provided date.")

    return await _fetch_wordle_data(requested_date.isoformat())


if __name__ == "__main__":
    mcp.run()
