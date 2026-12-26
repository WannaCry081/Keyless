import json
import os
import subprocess

from fastapi import HTTPException

from app.utils import extract_text

CLI_ENV = {key: value for key, value in os.environ.items() if key not in ("ANTHROPIC_API_KEY", "OPENAI_API_KEY")}


def build_command(model: str, system: str, messages: list[dict], stream: bool) -> tuple[list[str], str]:
    # shortcut: the CLIs take one prompt, so the chat history is flattened into a transcript.
    prompt = "\n\n".join(f"{message['role'].capitalize()}: {extract_text(message['content'])}" for message in messages)
    if "gpt" in model or "codex" in model:
        # shortcut: untested, codex CLI was not installed when this was written.
        return ["codex", "exec", "--skip-git-repo-check", "-m", model, "-"], f"{system}\n\n{prompt}".strip()
    command = ["claude", "-p", "--model", model, "--tools", "", "--no-session-persistence", "--setting-sources", ""]
    command += ["--output-format", "stream-json", "--verbose", "--include-partial-messages"] if stream else ["--output-format", "json"]
    if system:
        command += ["--system-prompt", system]
    return command, prompt


def run(model: str, system: str, messages: list[dict]) -> dict:
    """Run to completion. Returns {"text", "input_tokens", "output_tokens"}."""
    command, prompt = build_command(model, system, messages, stream=False)
    try:
        result = subprocess.run(command, check=False, input=prompt, capture_output=True, text=True, env=CLI_ENV, timeout=600)
    except FileNotFoundError:
        raise HTTPException(500, f"'{command[0]}' CLI not found. Install it and log in first.")
    if result.returncode != 0:
        raise HTTPException(502, result.stderr.strip() or result.stdout.strip())
    if command[0] == "codex":
        return {"text": result.stdout.strip(), "input_tokens": 0, "output_tokens": 0}
    data = json.loads(result.stdout)
    if data.get("is_error"):
        raise HTTPException(502, data.get("result", "claude error"))
    usage = data.get("usage", {})
    return {"text": data["result"], "input_tokens": usage.get("input_tokens", 0),
            "output_tokens": usage.get("output_tokens", 0)}


def stream_text(model: str, system: str, messages: list[dict]):
    """Start the CLI now (so a missing CLI is a normal HTTP error), then return a generator of text pieces."""
    command, prompt = build_command(model, system, messages, stream=True)
    if command[0] == "codex":
        text = run(model, system, messages)["text"]  # shortcut: codex is not streamed, it arrives as one piece.
        return iter([text])
    try:
        process = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env=CLI_ENV)
    except FileNotFoundError:
        raise HTTPException(500, "'claude' CLI not found. Install it and log in first.")
    process.stdin.write(prompt)
    process.stdin.close()

    def pieces():
        try:
            for line in process.stdout:
                cli_message = json.loads(line)
                if cli_message.get("type") == "result" and cli_message.get("is_error"):
                    raise RuntimeError(cli_message.get("result", "claude error"))
                event = cli_message.get("event", {})
                if event.get("type") == "content_block_delta" and event["delta"].get("type") == "text_delta":
                    yield event["delta"]["text"]
            if process.wait() != 0:
                raise RuntimeError(process.stderr.read().strip() or "claude exited with an error")
        finally:
            process.kill()  # stop the CLI if the client disconnects mid-stream
    return pieces()
