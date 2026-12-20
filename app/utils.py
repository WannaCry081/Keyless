import json


def extract_text(content: str | list[dict] | None) -> str:
    """Message content is either a string or a list of blocks; keep the text."""
    if isinstance(content, str):
        return content
    return "\n".join(block.get("text", "") for block in content or [] if block.get("type") == "text")


def format_server_sent_event(data: dict | str, event_name: str | None = None) -> str:
    """One Server-Sent Events message: an optional "event:" line, then a "data:" line."""
    body = data if isinstance(data, str) else json.dumps(data)
    return (f"event: {event_name}\n" if event_name else "") + f"data: {body}\n\n"
