import os

from fastapi import Depends, FastAPI

from app.api.routes import anthropic, openai
from app.core.auth import check_key

app = FastAPI(title="Keyless", dependencies=[Depends(check_key)])
app.include_router(anthropic.router)
app.include_router(openai.router)


if __name__ == "__main__":
    import uvicorn

    # Docker sets HOST=0.0.0.0 inside the container; compose still publishes on 127.0.0.1 only.
    uvicorn.run(app, host=os.environ.get("HOST", "127.0.0.1"), port=8000)
