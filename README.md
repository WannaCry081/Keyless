# Keyless

A local API server that runs requests through your logged-in `claude` (or `codex`) CLI, so you can develop against the Anthropic and OpenAI SDKs using your subscription instead of a paid API key.

> Local development only. Check your subscription's terms.

## Requirements

- [uv](https://docs.astral.sh/uv/)
- [Claude Code](https://docs.claude.com/en/docs/claude-code), logged in
- Optional: [Codex CLI](https://github.com/openai/codex), logged in, for `gpt`/`codex` models

## Setup

```bash
make install
make generate-key   # copy the key into .env as API_KEY=sk-keyless-...
make run            # serves http://127.0.0.1:8000
```

### Docker

With `API_KEY` already in `.env`:

```bash
claude setup-token   # add the token to .env as CLAUDE_CODE_OAUTH_TOKEN=...
make up              # make logs / make down
```

Codex is not included in the image.

## Usage

Point the SDK at Keyless and use your `API_KEY`.

```python
import anthropic

client = anthropic.Anthropic(base_url="http://127.0.0.1:8000", api_key="sk-keyless-...")
reply = client.messages.create(model="sonnet", max_tokens=500, messages=[{"role": "user", "content": "Hello!"}])
print(reply.content[0].text)
```

```python
import openai

client = openai.OpenAI(base_url="http://127.0.0.1:8000/v1", api_key="sk-keyless-...")
reply = client.chat.completions.create(model="sonnet", messages=[{"role": "user", "content": "Hello!"}])
print(reply.choices[0].message.content)
```

Swagger UI: http://127.0.0.1:8000/docs

| Endpoint | Format |
|---|---|
| `POST /v1/messages` | Anthropic |
| `POST /v1/chat/completions` | OpenAI |

**Models:** `haiku`, `sonnet`, `opus` or a full Claude model name. Names containing `gpt` or `codex` go to Codex.

## Limitations

- Text only: no images, no tool calling.
- Each request starts a CLI process, so it is slower than the real API.
- Streamed and Codex replies report 0 tokens.
- Codex support is untested.
