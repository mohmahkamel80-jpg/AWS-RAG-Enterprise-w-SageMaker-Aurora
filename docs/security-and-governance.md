# Security, Governance & Monitoring

## Governance & Monitoring Stack
- **SageMaker Model Monitor**: Tracks inference drift, data quality, and endpoint latency metrics.
- **Amazon CloudWatch**: Centralized logging, ECS container metrics, SageMaker inference latency dashboards, and alarm notifications.
- **AWS Secrets Manager**: Stores and automatically rotates database credentials, API keys, and IAM tokens.
- **AWS X-Ray**: End-to-end distributed tracing across ECS Fargate, SageMaker endpoints, and Aurora PostgreSQL.
- **AWS IAM & KMS**: Least-privilege task/execution roles and encryption at rest across S3, Aurora, ElastiCache, and SageMaker volumes.
