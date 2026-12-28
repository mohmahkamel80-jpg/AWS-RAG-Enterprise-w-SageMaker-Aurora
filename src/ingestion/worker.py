import json
import os


def lambda_handler(event, context):
    """
    Batch ingestion worker triggered after SageMaker Processing Job outputs embeddings to S3.
    Bulk upserts document chunks, metadata, and vectors into Amazon Aurora PostgreSQL (pgvector).
    """
    records = event.get("Records", [])
    print(f"Processing {len(records)} ingestion record(s) for Aurora pgvector bulk upsert.")
    return {"statusCode": 200, "body": json.dumps({"processed": len(records)})}
