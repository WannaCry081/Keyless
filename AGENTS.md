# AGENTS.md

Keyless: a local FastAPI server that answers Anthropic and OpenAI API requests by running the logged-in `claude` (or `codex`) CLI.

## Hard rules

- **Never read, print, edit or create `.env`.** Not with `cat`, `grep`, an editor or a script. If a value from it is needed, ask the user. Use `.env.example` to see which variables exist.
- Never commit unless the user asks.
- Never add a dependency to solve something a few lines can do.

## Structure

```text
app/
  main.py             # FastAPI app; run with `python -m app.main`
  utils.py            # small shared helpers
  api/routes/<provider>.py   # one router per API format
  core/auth.py        # API key check
  core/runner.py      # builds and runs the CLI command
scripts/              # one-off scripts, snake_case file names
```

- New endpoints go in `app/api/routes/`. Shared logic goes in `app/core/` or `app/utils.py`.
- No `src/` layout and no extra package nesting.
- When you move a file, update the imports, `Dockerfile`, `Makefile` and `README.md`.

## Naming (PEP 8)

| Thing | Style |
| --- | --- |
| variables, functions, arguments | `snake_case` |
| module-level constants | `UPPER_SNAKE_CASE` |
| classes | `CapWords`; exceptions end in `Error` |
| files and folders | short `lowercase`, underscores only if needed, no hyphens |

- **No abbreviations or one-letter names**, loop variables included: `message` not `m`/`msg`, `error` not `err`, `command` not `cmd`, `format_server_sent_event` not `sse`.
- No redundant suffixes: `routes/openai.py`, not `routes/openai_api.py`.
- Type hints on every function signature.

## Code style

- Write the smallest change that fully works. No unused options, wrappers or "for later" code.
- Comment only *why*, never *what*. Mark a known limit with `# shortcut: <limit>, <when to fix>`.
- Delete dead code. Don't comment it out.
- Imports go in three groups: standard library, third-party, then `app.*`.

## Running and testing

- `make install`, then `make run` (serves `http://127.0.0.1:8000`). Docker: `make up` / `make down`.
- Test both endpoints (`/v1/messages`, `/v1/chat/completions`), in normal and streaming mode, after changing routes or `runner.py`.
- Stop every server and container you start, and delete `__pycache__/` when you finish.
