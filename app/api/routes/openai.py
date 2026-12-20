import time
import uuid

from fastapi import APIRouter, Body
from fastapi.responses import StreamingResponse

from app.core.runner import run, stream_text
from app.utils import extract_text, format_server_sent_event

router = APIRouter()


@router.post("/v1/chat/completions")
def openai_chat(body: dict = Body(examples=[{
        "model": "haiku", "stream": False,
        "messages": [{"role": "system", "content": "Be brief."}, {"role": "user", "content": "Hello!"}]}])):

    model, messages = body["model"], body["messages"]
    system = "\n\n".join(extract_text(message["content"]) for message in messages if message["role"] in ("system", "developer"))
    messages = [message for message in messages if message["role"] not in ("system", "developer")]
    response_base = {"id": f"chatcmpl-{uuid.uuid4().hex}", "created": int(time.time()), "model": model}

    if body.get("stream"):
        pieces = stream_text(model, system, messages)

        def build_chunk(delta: dict, finish_reason: str | None = None) -> str:
            return format_server_sent_event({**response_base, "object": "chat.completion.chunk",
                                             "choices": [{"index": 0, "delta": delta, "finish_reason": finish_reason}]})

        def stream_chunks():
            yield build_chunk({"role": "assistant", "content": ""})
            try:
                for text in pieces:
                    yield build_chunk({"content": text})
            except RuntimeError as error:
                yield format_server_sent_event({"error": {"message": str(error), "type": "api_error"}})
                return
            yield build_chunk({}, "stop")
            yield format_server_sent_event("[DONE]")
        return StreamingResponse(stream_chunks(), media_type="text/event-stream")

    result = run(model, system, messages)
    return {**response_base, "object": "chat.completion",
            "choices": [{"index": 0, "message": {"role": "assistant", "content": result["text"]}, "finish_reason": "stop"}],
            "usage": {"prompt_tokens": result["input_tokens"], "completion_tokens": result["output_tokens"],
                      "total_tokens": result["input_tokens"] + result["output_tokens"]}}
