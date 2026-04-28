import os
import json
import re

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional

from app.agent.service import ask_assistant


class ChatRequest(BaseModel):
    question: str
    session_id: str


class ChatResponse(BaseModel):
    answer: str
    suggestions: Optional[List[str]] = []


app = FastAPI(title="AI Agent HTTP Server")
memory_store: dict[str, list[dict[str, str]]] = {}

origins = [os.getenv("ALLOWED_ORIGIN", "http://localhost:4200")]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"]
)

def extract_json(text: str):
    try:
        return json.loads(text)
    except:
        pass

    try:
        match = re.search(r'\{.*\}', text, re.DOTALL)
        if match:
            return json.loads(match.group())
    except:
        pass

    return None

@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/chat", response_model=ChatResponse)
def chat(body: ChatRequest):
    question = body.question.strip()
    session_id = body.session_id.strip()

    if not question:
        raise HTTPException(
            status_code=400,
            detail="The field 'question' is required."
        )
    if not session_id:
        raise HTTPException(
            status_code=400,
            detail="The field 'session_id' is required."
        )

    try:
        history = memory_store.get(session_id, [])
        raw_response = ask_assistant(question, history)
        parsed = extract_json(raw_response)

        if parsed:
            answer = parsed.get("answer", "")
            suggestions = parsed.get("suggestions", [])
        else:
            answer = raw_response
            suggestions = []

        history.append({"role": "user", "content": question})
        assistant_history = answer
        if suggestions:
            suggestions_history = "\n".join(f"- {item}" for item in suggestions)
            assistant_history = f"{answer}\n\nSugestões oferecidas:\n{suggestions_history}"

        history.append({"role": "assistant", "content": assistant_history})
        memory_store[session_id] = history[-10:]

    except Exception as exception:
        raise HTTPException(
            status_code=500,
            detail=f"Could not generate the assistant response. {exception}"
        )

    return {
        "answer": answer,
        "suggestions": suggestions
    }


if __name__ == "__main__":
    import uvicorn

    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "8000"))
    uvicorn.run("app.server:app", host=host, port=port, log_level="info")

