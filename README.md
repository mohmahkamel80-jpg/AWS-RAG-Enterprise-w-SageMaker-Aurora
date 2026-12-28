# Enterprise RAG with Amazon SageMaker & Amazon Aurora (pgvector)

A high-performance, enterprise-grade **Retrieval-Augmented Generation (RAG)** architecture built on **Amazon ECS Fargate**, **Amazon SageMaker** (custom/open-source LLMs & embeddings), and **Amazon Aurora PostgreSQL with `pgvector`** for hybrid SQL + vector similarity search.

![Architecture Diagram](assets/architecture-diagram.jpg)

---

## 📋 Overview

This repository provides complete solution architecture documentation, AWS Well-Architected alignment, deployment templates, and starter Python/FastAPI code for **Option 2: Enterprise RAG with Amazon SageMaker & Amazon Aurora (pgvector)**.

### Key Features & Capabilities
- **Custom Open-Source LLMs**: Deploy and scale models like **Llama-3-70B** or **Mistral** on multi-GPU instances using **SageMaker Real-Time Endpoints** and **SageMaker Inference Components**.
- **Dedicated Embedding Endpoint**: Host embedding models (e.g., `BGE-large-en-v1.5` / HuggingFace text-embedding models) on SageMaker for low-latency vectorization.
- **Hybrid SQL + Vector Search**: **Amazon Aurora PostgreSQL (Multi-AZ)** with the `pgvector` extension stores relational enterprise metadata alongside 1536/1024-dim vector embeddings, indexed with **HNSW / IVFFlat**.
- **High-Throughput Session & Prompt Caching**: **Amazon ElastiCache for Redis** provides a distributed session store and prompt/query caching layer.
- **Scalable Microservices Orchestration**: **Amazon ECS Fargate** runs the Python/FastAPI RAG API microservice (LangChain/LlamaIndex) behind an **Application Load Balancer (ALB)** with TLS termination.
- **Enterprise Governance & Security**: **SageMaker Model Registry / Feature Store**, **SageMaker Model Monitor**, **AWS Secrets Manager** rotation, **AWS KMS** encryption, and **AWS X-Ray** distributed tracing.

---

## 🏗️ Request & Deployment Flow

1. **Client Request**: Client sends a natural language query through the **Application Load Balancer (ALB)** (HTTPS/TLS on port 443).
2. **Authentication & Routing**: **ECS Fargate** RAG API microservice receives the request and authenticates it.
3. **Query Vectorization**: ECS calls the **SageMaker Embedding Endpoint** (`BGE-large-en-v1.5`) to vectorize the user query.
4. **Vector Similarity Search**: Query vector is sent to **Amazon Aurora PostgreSQL (`pgvector`)** using SQL with cosine distance (`<=>`).
5. **Context Retrieval**: Aurora retrieves the top-K matching document chunks with relational source metadata.
6. **Prompt Construction**: ECS Fargate constructs the augmented prompt with retrieved context and conversation state.
7. **LLM Generation**: Prompt is sent to the **SageMaker LLM Endpoint** (`Llama-3-70B` / `Mistral`) for text generation (streaming response supported).
8. **Response & Caching**: Generated response is validated and returned to the client; session state is saved in **Amazon ElastiCache for Redis**.

---

## 🔄 Ingestion & Processing Pipeline

1. **Amazon S3 (Enterprise Data Lake)**: Stores raw documents, PDFs, internal wikis, and database dumps.
2. **AWS Glue / Amazon EMR**: Distributed document parsing, cleaning, and text extraction.
3. **Amazon SageMaker Pipelines / Processing Job**: Tokenization, chunking, and embedding generation via the SageMaker endpoint.
4. **AWS Lambda / Batch Ingestion Worker**: Bulk upserts document chunks, metadata, and vector embeddings into **Aurora PostgreSQL (`pgvector`)**.

---

## 📂 Repository Structure

```text
aws-enterprise-rag-sagemaker-aurora/
├── assets/
│   └── architecture-diagram.jpg      # High-resolution AWS architecture diagram
├── docs/
│   ├── architecture-deep-dive.md     # VPC, subnets, SageMaker endpoints & Aurora pgvector specs
│   ├── security-and-governance.md    # IAM, KMS, Secrets Manager, Model Monitor & observability
│   └── diagrams/
│       └── flow.mmd                  # Editable Mermaid sequence diagram
├── infrastructure/
│   ├── template.yaml                 # Starter CloudFormation / SAM template
│   └── init-pgvector.sql             # Aurora PostgreSQL pgvector schema & HNSW index setup
├── src/
│   ├── api/
│   │   ├── main.py                   # FastAPI RAG orchestration microservice (ECS Fargate)
│   │   └── requirements.txt          # Python dependencies
│   └── ingestion/
│       └── worker.py                 # Lambda batch ingestion worker for Aurora pgvector
├── .gitignore
├── LICENSE
└── README.md
```

---

## 🚀 Quick Start & Deployment

### 1. Initialize Aurora PostgreSQL `pgvector`
Connect to your Aurora PostgreSQL cluster writer endpoint and run:
```bash
psql -h <aurora-cluster-endpoint> -U postgres -d ragdb -f infrastructure/init-pgvector.sql
```

### 2. Run the FastAPI Service Locally
```bash
cd src/api
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

### 3. Deploy AWS Infrastructure
```bash
cd infrastructure
aws cloudformation deploy   --template-file template.yaml   --stack-name enterprise-rag-sagemaker-aurora   --capabilities CAPABILITY_IAM
```

---

## 📝 License
This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
