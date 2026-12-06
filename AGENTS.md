# AGENTS.md

Guide for coding agents in this repo. Human contributors: see [CONTRIBUTING.md](./CONTRIBUTING.md).

## What this is

An MCP server with one FastMCP 4 tool, `get_wordle_solution`. The tool checks the date and gets the puzzle from the NYT Wordle JSON API.

- Code: `src/mcp_wordle/main.py`
- Tests: `tests/test_main.py`

## Commands

| Task | Command |
|------|---------|
| Set up | `uv sync` |
| Test (offline) | `uv run pytest` |
| Lint and format | `uv run ruff check .` and `uv run ruff format .` |
| Run over stdio | `uv run mcp-wordle` |
| Build the image | `docker build -t mcp-wordle:dev .` |

## Rules

- Use uv for all package work: `uv add`, `uv remove`, `uv lock --upgrade`, `uv python pin`, `uv version --bump`. Do not edit dependency lines by hand.
- Python: `.python-version` (3.14) is the pin. `requires-python` (>=3.12) is the floor. CI tests both. Below 3.12, pydantic rejects `typing.TypedDict`.
- Docstrings use reST field tags: `:param:`, `:returns:`, `:raises:`. Do not use Epytext `@param`, because FastMCP cannot parse it. In the tool docstring, the text before the first tag is the MCP tool description, and the `:param:` text goes into the input schema.
- Label the flow inside a function with one-line `# Step N:` comments (`# Step N.M:` for sub-steps). Other comments only explain a non-obvious why.
- Raise `fastmcp.exceptions.ToolError` for errors that the client must see.
- No em dashes and no emoji.

## Tests

- One behavior per test. Mock HTTP with the respx `respx_mock` fixture. Never call the real NYT API.
- Use `fastmcp.Client(mcp)` for protocol-level checks (tool listing, results, errors).
- If a test fails, find the cause in the code. Do not change the test to make it pass.

## CI and release

- `ci.yml` runs `validate.yml` on pushes to `master` and on pull requests: ruff, pytest on Python 3.12 and 3.14, and a `uvx` start check.
- Only a `vX.Y.Z` tag builds the Docker image (`publish-image.yml`). The tag must match the `pyproject.toml` version. To release: `uv version --bump <part>`, commit, then push the tag.
- `astral-sh/setup-uv` has no moving major tag. Pin it by commit SHA with a `# vX.Y.Z` comment. Pin other actions by major tag.

## Commits

Conventional Commits, one concern per commit, subject at most 50 characters.
