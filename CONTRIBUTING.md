<!-- omit from toc -->
# Contributing to Wordle MCP (Python)

Thanks for taking the time to contribute! This guide covers everything you need to get from a fresh clone to an open pull request.

<!-- omit from toc -->
# Index
- [Prerequisites](#prerequisites)
- [Getting Set Up](#getting-set-up)
  - [Option A: GitHub Codespaces / Dev Container](#option-a-github-codespaces--dev-container)
  - [Option B: Local Setup](#option-b-local-setup)
- [Project Structure](#project-structure)
- [Running the Server Locally](#running-the-server-locally)
- [Running Tests](#running-tests)
- [Making Changes](#making-changes)
- [Commit Messages](#commit-messages)
- [Opening a Pull Request](#opening-a-pull-request)
- [Releasing](#releasing)

---

# Prerequisites

- [Python 3.14](https://www.python.org/downloads/) (see [`.python-version`](./.python-version))
- [`uv`](https://docs.astral.sh/uv/getting-started/installation/) for dependency management and running scripts
- [Docker](https://www.docker.com) (optional, only needed if you're changing the `Dockerfile` or testing the container image)
- [Git](https://git-scm.com)

# Getting Set Up

## Option A: GitHub Codespaces / Dev Container

The fastest way to start: click the "Open in GitHub Codespaces" badge in the [README](./README.md), or open the repo in VS Code with the Dev Containers extension. The [`.devcontainer`](./.devcontainer/devcontainer.json) config installs Python, `uv`, and syncs dependencies for you automatically.

## Option B: Local Setup

1. Fork the repo, then clone your fork:

   ```bash
   git clone https://github.com/<your-username>/mcp-wordle-python.git
   cd mcp-wordle-python
   ```

2. Install dependencies (this creates a `.venv` and installs both runtime and dev dependencies):

   ```bash
   uv sync
   ```

3. Create a branch for your change:

   ```bash
   git checkout -b your-branch-name
   ```

# Project Structure

```
.
├── src/mcp_wordle/main.py   # The MCP server: tool definitions and Wordle API logic
├── tests/                   # pytest regression and MCP client tests
├── Dockerfile               # Multi-stage build used by the published image
└── .github/workflows/       # CI (lint, tests, uvx check) and the tag-based release
```

The server itself is intentionally small: one FastMCP tool (`get_wordle_solution`) that validates a requested date and fetches the corresponding solution from the NYT Wordle API. Keep additions consistent with that. This project favors small, direct functions over added abstraction.

# Running the Server Locally

You can run the server directly to confirm it starts:

```bash
uv run mcp-wordle
```

It communicates over stdio, so it won't print much beyond a startup banner until an MCP client (e.g. the [MCP Inspector](https://modelcontextprotocol.io/docs/tools/inspector), Claude Desktop, or Claude Code) connects to it. To try it against a real client, point your MCP client config at your local checkout instead of the published package, e.g.:

```json
{
  "mcpServers": {
    "Wordle MCP (dev)": {
      "command": "uv",
      "args": ["--directory", "/path/to/your/clone", "run", "mcp-wordle"]
    }
  }
}
```

# Running Tests

```bash
uv run pytest
uv run ruff check .
uv run ruff format --check .
```

Tests use `pytest` with `respx` to mock the Wordle API's HTTP responses, so they run offline and don't hit the real API. Some tests call the server through an in-memory MCP client, so they also catch protocol-level breaks after a FastMCP upgrade. If you add or change behavior in `src/mcp_wordle/main.py`, add or update a corresponding test in `tests/test_main.py`.

Every push to `master` and every pull request runs the [CI workflow](./.github/workflows/ci.yml). It runs ruff, runs the test suite on the lowest supported Python and the pinned one, and checks that the package installs and starts via `uvx`. A pull request needs this to pass before it can be merged. CI does not build the Docker image: only a release tag does (see [Releasing](./README.md#releasing)).

# Making Changes

- Keep changes focused. Unrelated cleanup or refactoring should be a separate PR.
- Match the existing style: plain functions over unnecessary classes.
- Give every function a short reST docstring (`:param:`, `:returns:`, `:raises:`). FastMCP sends the tool's docstring to the client as the tool description, so keep it short and accurate.
- Label the flow inside a function with one-line `# Step N:` comments (`# Step N.M:` for sub-steps). Other comments only explain a *why* that the code cannot show.
- Add or change dependencies with `uv add` / `uv remove`, never by editing `pyproject.toml` by hand.
- If you're changing the Dockerfile, validate it builds locally before pushing:

  ```bash
  docker build -t mcp-wordle:dev .
  ```

# Commit Messages

This project follows [Conventional Commits](https://www.conventionalcommits.org/). Prefix your commit message with the type of change, e.g.:

- `feat: add support for X`
- `fix: correct date validation off-by-one`
- `test: add coverage for Y`
- `docs: update README`
- `ci: adjust workflow trigger`
- `chore: bump dependency`

# Opening a Pull Request

1. Push your branch to your fork.
2. Open a [Pull Request](https://github.com/cr2007/mcp-wordle-python/compare) against `master`.
3. Describe what changed and why. Link any related issues.
4. Make sure CI is green before requesting review.

# Releasing

Releases are maintainer-triggered via git tags, not part of a typical contribution. See the [README's Releasing section](./README.md#releasing) if you need the details.
