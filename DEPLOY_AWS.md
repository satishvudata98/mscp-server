# AWS Deployment (Single Service, No Compose)

This service can run as a single container on AWS App Runner, ECS Fargate, or EC2.
No Docker Compose is needed.

## Runtime behavior

- Running `python server.py` now auto-initializes embeddings if `./chroma_db` is empty.
- You can still run `python embed.py` manually, but it is optional.

## Required environment variables

Set these at runtime (AWS service configuration, not Docker build):

- `AZURE_OPENAI_API_KEY`
- `AZURE_OPENAI_ENDPOINT`
- `OPENAI_API_VERSION`
- `PORT` (optional, defaults to `9000`)

## Build image

```bash
docker build -t sharp-mcp:latest .
```

## Run locally

```bash
docker run --rm -p 9000:9000 \
  -e AZURE_OPENAI_API_KEY="<your-key>" \
  -e AZURE_OPENAI_ENDPOINT="<your-endpoint>" \
  -e OPENAI_API_VERSION="2024-12-01-preview" \
  -e PORT="9000" \
  sharp-mcp:latest
```

## Push to Amazon ECR (example)

```bash
aws ecr create-repository --repository-name sharp-mcp
aws ecr get-login-password --region <region> | docker login --username AWS --password-stdin <account-id>.dkr.ecr.<region>.amazonaws.com
docker tag sharp-mcp:latest <account-id>.dkr.ecr.<region>.amazonaws.com/sharp-mcp:latest
docker push <account-id>.dkr.ecr.<region>.amazonaws.com/sharp-mcp:latest
```

## Deploy options

1. App Runner (simplest):
   - Source image: ECR image above
   - Port: `9000`
   - Set env vars in service settings

2. ECS Fargate:
   - Task definition: one container, container port `9000`
   - Service behind Application Load Balancer
   - Set env vars via task definition or Secrets Manager

3. EC2 + Docker:
   - Pull image from ECR
   - Run with `docker run` and restart policy

## Production notes

- Keep secrets in AWS Secrets Manager or SSM Parameter Store.
- The local `chroma_db` in container storage is ephemeral unless you mount persistent volume.
- If you need long-term persistent vector data, use EFS (ECS/EC2) or rebuild embeddings at startup.
