# TodoList Application - Jenkins + EKS Deployment

A simple Django task application that can be built and deployed from Jenkins to AWS EKS.

## What changed
- Added a runnable Jenkins pipeline in `Jenkinsfile`
- Kept the existing Docker build working for the Django app
- Updated Kubernetes deployment manifest to use a placeholder image
- Simplified instructions for local and Jenkins deployment

## Project structure
- `todolist/` — Django application code
- `terraform/` — Infrastructure definitions
- `k8s/` — Kubernetes manifests
- `monitoring/` — Prometheus and Grafana configs
- `Dockerfile` — Docker image build
- `Jenkinsfile` — Jenkins pipeline definition
- `requirements.txt` — Python dependencies

## Jenkins pipeline overview
The pipeline does:
1. Checkout the repository
2. Optionally run Terraform (`DEPLOY_INFRA`)
3. Build a Docker image
4. Push the image to AWS ECR
5. Deploy the application to EKS

### Required Jenkins credentials
- `aws-access-key-id`
- `aws-secret-access-key`

### Pipeline parameters
- `AWS_REGION` — AWS region, default `ap-south-1`
- `AWS_ACCOUNT_ID` — AWS account ID for ECR
- `EKS_CLUSTER` — EKS cluster name, default `todolist-cluster`
- `NAMESPACE` — Kubernetes namespace, default `todolist`
- `IMAGE_TAG` — Docker image tag, default `latest`
- `DEPLOY_INFRA` — Run Terraform stage, default `false`
- `DEPLOY_APP` — Build and deploy app, default `true`

## Local development
From the repository root:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cd todolist
python manage.py migrate
python manage.py runserver 0.0.0.0:8000
```

Open `http://127.0.0.1:8000`.

## Local Docker build

```bash
docker build -t todolist-app .
```

## Jenkins usage
1. Create a Jenkins pipeline job for this repository.
2. Add `aws-access-key-id` and `aws-secret-access-key` credentials.
3. Set `AWS_ACCOUNT_ID` and other required parameters.
4. Run the pipeline.

## Notes for deployment
- Jenkins must have `docker`, `aws`, and `kubectl` installed on the agent.
- The pipeline uses the ECR repository `share-task-web`.
- Kubernetes deployment files are `k8s/00-namespace-rbac-config.yaml` and `k8s/01-deployment.yaml`.
- `k8s/01-deployment.yaml` now uses a placeholder image and is updated by Jenkins before apply.

## Common issues
- ECR push fails: verify AWS credentials and ECR permissions.
- EKS deploy fails: verify the EKS cluster name and `kubectl` access.
- Docker build fails: verify `docker` is available on the Jenkins agent.
