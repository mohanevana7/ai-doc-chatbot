from fastapi import FastAPI
from pydantic import BaseModel

from gdoc_loader import load_google_doc
from chunker import chunk_text
from vector_store import create_embeddings, build_index, retrieve
from llm import generate_answer

app = FastAPI()
history = []

class Request(BaseModel):
    doc_url: str
    question: str

@app.post("/chat")
def chat(req: Request):
    try:
        text = load_google_doc(req.doc_url)
    except Exception as e:
        return {"answer": str(e)}

    chunks = chunk_text(text)
    embeddings = create_embeddings(chunks)
    index = build_index(embeddings)

    relevant = retrieve(req.question, index, chunks)
    answer = generate_answer(req.question, relevant, history[-5:])

    history.append((req.question, answer))
    return {"answer": answer}
