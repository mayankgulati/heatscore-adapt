import os
from fastapi import FastAPI
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel
import anthropic

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

app = FastAPI()


class ClaudeRequest(BaseModel):
    system: str
    user: str


@app.post("/api/claude")
async def claude_endpoint(request: ClaudeRequest):
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        return JSONResponse(status_code=500, content={"error": "ANTHROPIC_API_KEY not set"})
    try:
        client = anthropic.Anthropic(api_key=api_key)
        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=1024,
            system=[{
                "type": "text",
                "text": request.system,
                "cache_control": {"type": "ephemeral"}
            }],
            messages=[{"role": "user", "content": request.user}]
        )
        content = ""
        for block in response.content:
            if block.type == "text":
                content = block.text
                break
        return {"content": content}
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})


@app.get("/")
async def serve_index():
    return FileResponse("index.html")
