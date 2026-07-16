"""
Created on 2025-06-27 23:15:13 Thursday

@author: Chandrashekhar R
"""

from datetime import date, timedelta
from typing import TypedDict, Union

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


class WordleError(TypedDict):
    status: str
    errors: list[str]
    results: list


def _is_date_in_range(target_date: date) -> bool:
    latest_available = date.today() + timedelta(days=MAX_DAYS_IN_FUTURE)
    return WORDLE_LAUNCH_DATE <= target_date <= latest_available


async def _fetch_wordle_data(target_date: str) -> Union[WordleAPIData, WordleError]:
    url = WORDLE_API_URL.format(date=target_date)

    async with httpx.AsyncClient() as client:
        response = await client.get(url, timeout=300)
        return response.json()


@mcp.tool(
    name="get_wordle_solution",
    description=(
        "Fetches the Wordle of a particular date provided "
        "between 2021-05-19 to 23 days future"
    ),
    annotations={"readOnlyHint": True},
)
async def get_wordle_data(
    target_date: str | None = None,
) -> Union[WordleAPIData, WordleError]:
    """
    Args:
        target_date: Target date in YYYY-MM-DD format. Defaults to today.

    Returns solution, puzzle id, and metadata (editor, days since launch, etc.)
    for the requested date. Raises ToolError if the date falls outside
    2021-05-19 through 23 days from today.
    """
    if target_date is None:
        target_date = date.today().isoformat()

    requested_date = date.fromisoformat(target_date)

    if not _is_date_in_range(requested_date):
        raise ToolError("Wordle solution not available for the provided date.")

    return await _fetch_wordle_data(target_date)


if __name__ == "__main__":
    mcp.run()
