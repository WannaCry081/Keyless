import uuid

from fastapi import APIRouter, Body
from fastapi.responses import StreamingResponse

from app.core.runner import run, stream_text
from app.utils import extract_text, format_server_sent_event

router = APIRouter()


@router.post("/v1/messages")
def anthropic_messages(body: dict = Body(examples=[{
        "model": "haiku", "max_tokens": 100, "system": "Be brief.", "stream": False,
        "messages": [{"role": "user", "content": "Hello!"}]}])):

    model, system = body["model"], extract_text(body.get("system", ""))
    message_id = f"msg_{uuid.uuid4().hex}"

    if not body.get("stream"):
        result = run(model, system, body["messages"])
        return {"id": message_id, "type": "message", "role": "assistant", "model": model,
                "content": [{"type": "text", "text": result["text"]}], "stop_reason": "end_turn", "stop_sequence": None,
                "usage": {"input_tokens": result["input_tokens"], "output_tokens": result["output_tokens"]}}

    pieces = stream_text(model, system, body["messages"])

    def events():
        yield format_server_sent_event({"type": "message_start", "message": {
            "id": message_id, "type": "message", "role": "assistant", "model": model, "content": [],
            "stop_reason": None, "stop_sequence": None, "usage": {"input_tokens": 0, "output_tokens": 0}}}, "message_start")
        yield format_server_sent_event({"type": "content_block_start", "index": 0, "content_block": {"type": "text", "text": ""}}, "content_block_start")
        try:
            for text in pieces:
                yield format_server_sent_event({"type": "content_block_delta", "index": 0, "delta": {"type": "text_delta", "text": text}}, "content_block_delta")
        except RuntimeError as error:
            yield format_server_sent_event({"type": "error", "error": {"type": "api_error", "message": str(error)}}, "error")
            return
        yield format_server_sent_event({"type": "content_block_stop", "index": 0}, "content_block_stop")
        yield format_server_sent_event({
            "type": "message_delta", "delta": {"stop_reason": "end_turn", "stop_sequence": None},
            "usage": {"output_tokens": 0}}, "message_delta")
        yield format_server_sent_event({"type": "message_stop"}, "message_stop")
    return StreamingResponse(events(), media_type="text/event-stream")
