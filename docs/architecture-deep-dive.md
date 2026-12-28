# Architecture Deep Dive

## 1. Network & Compute Layer
- **AWS Region**: `us-east-1`
- **VPC CIDR**: `10.0.0.0/16` spanning **2 Availability Zones**.
- **Public Subnet**: Hosts the **Application Load Balancer (ALB)** with path-based routing and TLS termination (SSL/HTTPS on port 443).
- **Private Subnets (ECS Cluster)**: Runs the **RAG API Microservice** on **Amazon ECS Fargate** (Python/FastAPI, LangChain/LlamaIndex).
- **Private Data Subnet**: Hosts **Amazon Aurora PostgreSQL (Multi-AZ)** with `pgvector` and Primary + Read Replicas.

## 2. Amazon SageMaker Inference Environment
| Component | Purpose | Example Model / Config |
| :--- | :--- | :--- |
| **Embedding Endpoint** | Converts text chunks and user queries into dense vectors | `BGE-large-en-v1.5` / HuggingFace |
| **LLM Inference Endpoint** | Generates grounded natural language responses | `Llama-3-70B` / `Mistral` on multi-GPU via Inference Components |
| **Feature Store / Model Registry** | Model versioning, lineage, and governance | Managed SageMaker metadata store |

## 3. Database & Caching Tier
- **Amazon Aurora PostgreSQL (`pgvector`)**: Relational enterprise data + vector embeddings (1536/1024-dim) indexed with **HNSW / IVFFlat**.
- **Amazon ElastiCache Redis**: Distributed session store and prompt/query cache to reduce inference latency and GPU cost.
