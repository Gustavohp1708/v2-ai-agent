import os

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from app.agent.service import ask_assistant


class ChatRequest(BaseModel):
    question: str


class ChatResponse(BaseModel):
    answer: str


app = FastAPI(title="AI Agent HTTP Server")

origins = [os.getenv("ALLOWED_ORIGIN", "http://localhost:4200")]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"]
)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/chat", response_model=ChatResponse)
def chat(body: ChatRequest):
    question = body.question.strip()
    if not question:
        raise HTTPException(status_code=400, detail="The field 'question' is required.")

    try:
        answer = ask_assistant(question)
    except Exception as exception:
        raise HTTPException(
            status_code=500,
            detail=f"Could not generate the assistant response. {exception}"
        )

    return {"answer": answer}


if __name__ == "__main__":
    import uvicorn

    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "8000"))
    uvicorn.run("app.server:app", host=host, port=port, log_level="info")


if __name__ == '__main__':
    run_server()
