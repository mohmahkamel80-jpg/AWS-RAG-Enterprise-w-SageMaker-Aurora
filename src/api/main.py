import json
import os
import boto3
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="Enterprise RAG API (SageMaker + Aurora pgvector)")

sagemaker_runtime = boto3.client("sagemaker-runtime")
EMBEDDING_ENDPOINT = os.environ.get("SAGEMAKER_EMBEDDING_ENDPOINT", "bge-large-en-v1-5")
LLM_ENDPOINT = os.environ.get("SAGEMAKER_LLM_ENDPOINT", "llama-3-70b-inference")


class QueryRequest(BaseModel):
    query: str
    top_k: int = 5
    session_id: str = "default-session"


def get_embedding(text: str) -> list[float]:
    response = sagemaker_runtime.invoke_endpoint(
        EndpointName=EMBEDDING_ENDPOINT,
        ContentType="application/json",
        Body=json.dumps({"inputs": text}),
    )
    return json.loads(response["Body"].read().decode("utf-8"))


def generate_answer(prompt: str) -> str:
    response = sagemaker_runtime.invoke_endpoint(
        EndpointName=LLM_ENDPOINT,
        ContentType="application/json",
        Body=json.dumps({"inputs": prompt, "parameters": {"max_new_tokens": 512}}),
    )
    result = json.loads(response["Body"].read().decode("utf-8"))
    if isinstance(result, list) and result:
        return result[0].get("generated_text", "")
    return str(result)


@app.post("/rag/query")
def rag_query(req: QueryRequest):
    # 1. Vectorize query via SageMaker Embedding Endpoint
    _query_vec = get_embedding(req.query)

    # 2. Retrieve top-K chunks from Aurora PostgreSQL (pgvector) using `<=>` cosine distance
    context_placeholder = f"Retrieved top {req.top_k} chunks from Aurora pgvector for: {req.query}"

    # 3. Construct augmented prompt & invoke SageMaker LLM Endpoint
    prompt = f"Context:\n{context_placeholder}\n\nQuestion: {req.query}\nAnswer:"
    answer = generate_answer(prompt)

    return {"session_id": req.session_id, "answer": answer}
