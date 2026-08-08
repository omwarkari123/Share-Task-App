# Share-Task Application - Complete Project Documentation

## Table of Contents
1. [Project Overview](#project-overview)
2. [Architecture](#architecture)
3. [Step-by-Step Setup Guide](#step-by-step-setup-guide)
4. [Technology Stack](#technology-stack)
5. [Deployment Process](#deployment-process)
6. [Key Components](#key-components)
7. [Troubleshooting](#troubleshooting)

---

## Project Overview

**Share-Task** is a Django-based task management application deployed on AWS EKS (Elastic Kubernetes Service) with automatic CI/CD pipeline using Jenkins.

### What does it do?
- Users can create, assign, and track tasks
- Real-time chat with file attachments
- Leaderboard system for gamification
- Multiple app modules: tasks, chat, notes, subscription, leaderboard

### Why use this setup?
- **Scalability**: Kubernetes automatically scales pods based on load
- **High Availability**: Multiple replicas ensure no single point of failure
- **Automation**: Jenkins pipeline handles build, test, and deployment automatically
- **Cost-Effective**: Pay only for resources used in AWS

---

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    End User (Browser)                        │
└──────────────┬──────────────────────────────────────────────┘
               │
               ↓ (HTTPS via Let's Encrypt)
┌─────────────────────────────────────────────────────────────┐
│         AWS Route 53 (DNS Management)                       │
│      Points share-task.xyz to AWS Load Balancer            │
└──────────────┬──────────────────────────────────────────────┘
               │
               ↓
┌─────────────────────────────────────────────────────────────┐
│    AWS Network Load Balancer (NLB)                          │
│      (ac652c5b8c...elb.ap-south-1.amazonaws.com)          │
└──────────────┬──────────────────────────────────────────────┘
               │
               ↓
┌─────────────────────────────────────────────────────────────┐
│         NGINX Ingress Controller                             │
│      (Routes traffic to services inside Kubernetes)        │
└──────────────┬──────────────────────────────────────────────┘
               │
               ↓
┌─────────────────────────────────────────────────────────────┐
│          EKS Cluster (Kubernetes)                           │
├─────────────────────────────────────────────────────────────┤
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │  todolist-   │  │  todolist-   │  │   Database  │      │
│  │   app Pod    │  │   app Pod    │  │  (Postgres) │      │
│  │  (Django)    │  │  (Django)    │  │             │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
│                                                             │
│  ┌──────────────┐  ┌──────────────┐                        │
│  │    Redis     │  │  Prometheus  │                        │
│  │   (Cache)    │  │  (Metrics)   │                        │
│  └──────────────┘  └──────────────┘                        │
└─────────────────────────────────────────────────────────────┘
```

---

## Step-by-Step Setup Guide

### Phase 1: LOCAL SETUP (Development)

#### Step 1.1: Clone Repository
```bash
git clone https://github.com/omwarkri/ShareTask-App.git
cd ShareTask-App
```

#### Step 1.2: Create Python Virtual Environment
```bash
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

#### Step 1.3: Install Dependencies
```bash
pip install -r requirements.txt
```

#### Step 1.4: Set Up Django
```bash
cd todolist
python manage.py migrate              # Create database tables
python manage.py createsuperuser      # Create admin user
python manage.py collectstatic        # Collect static files
python manage.py runserver 0.0.0.0:8000
```

#### Step 1.5: Access Application
Open browser: `http://127.0.0.1:8000`

---

### Phase 2: DOCKER BUILD

#### Step 2.1: Build Docker Image
```bash
docker build -t todolist-app:latest .
```

#### Step 2.2: Test Image Locally
```bash
docker run -p 8000:8000 todolist-app:latest
```

#### Step 2.3: What does Dockerfile do?
```dockerfile
FROM python:3.12-slim              # Start from lightweight Python image
WORKDIR /app                        # Set working directory inside container
COPY requirements.txt .             # Copy requirements file
RUN pip install -r requirements.txt # Install Python packages
COPY todolist/ .                    # Copy Django app code
RUN useradd -m app                  # Create non-root user for security
USER app                            # Switch to non-root user
```

---

### Phase 3: ECR (Elastic Container Registry) - AWS

#### Step 3.1: Create ECR Repository
```bash
aws ecr create-repository \
  --repository-name share-task-web \
  --region ap-south-1
```

#### Step 3.2: Push Image to ECR
```bash
# Login to ECR
aws ecr get-login-password --region ap-south-1 | \
docker login --username AWS --password-stdin 782696281574.dkr.ecr.ap-south-1.amazonaws.com

# Tag and push
docker tag todolist-app:latest 782696281574.dkr.ecr.ap-south-1.amazonaws.com/share-task-web:latest
docker push 782696281574.dkr.ecr.ap-south-1.amazonaws.com/share-task-web:latest
```

---

### Phase 4: EKS DEPLOYMENT

#### Step 4.1: Prerequisites
- AWS account with EKS cluster (`todolist-cluster`)
- kubectl installed
- AWS CLI configured

#### Step 4.2: Connect to Cluster
```bash
aws eks update-kubeconfig \
  --region ap-south-1 \
  --name todolist-cluster
```

#### Step 4.3: Apply Kubernetes Manifests
```bash
# Create namespace and setup (database, redis, etc.)
kubectl apply -f k8s/00-namespace-rbac-config.yaml

# Deploy application
kubectl apply -f k8s/01-deployment.yaml

# Create service (exposes app to network)
kubectl apply -f k8s/04-service-nodeport.yaml

# Setup ingress for HTTPS
kubectl apply -f k8s/03-ingress.yaml
```

#### Step 4.4: Verify Deployment
```bash
kubectl get pods -n todolist
kubectl get svc -n todolist
kubectl get ingress -n todolist
```

---

### Phase 5: DNS & HTTPS SETUP

#### Step 5.1: Update Domain Nameservers
Login to GoDaddy → DNS Settings → Change nameservers to:
```
ns-1416.awsdns-49.org
ns-1979.awsdns-55.co.uk
ns-534.awsdns-02.net
ns-74.awsdns-09.com
```

#### Step 5.2: Verify DNS Propagation
```bash
dig +short NS share-task.xyz
# Should show Route 53 nameservers
```

#### Step 5.3: Certificate Auto-Issuance
- cert-manager automatically requests Let's Encrypt certificate
- ACME validates domain ownership
- TLS certificate issued within 5-10 minutes

#### Step 5.4: Access Application
```
https://share-task.xyz
https://www.share-task.xyz
```

---

### Phase 6: CI/CD PIPELINE (Jenkins)

#### Step 6.1: Jenkins Job Configuration
1. Create Pipeline job in Jenkins
2. Connect to GitHub repository
3. Use `Jenkinsfile` from repo

#### Step 6.2: Pipeline Stages
```
1. Clone Code
   └─ Checkout from GitHub main branch

2. Build Docker Image
   └─ docker build -t IMAGE_TAG .
   └─ docker tag IMAGE_TAG IMAGE_TAG:latest

3. Push to ECR
   └─ aws ecr get-login-password | docker login
   └─ docker push IMAGE_TAG
   └─ docker push IMAGE_TAG:latest

4. Deploy to EKS
   └─ kubectl apply -f k8s/00-namespace-rbac-config.yaml
   └─ kubectl apply -f k8s/01-deployment.yaml
   └─ kubectl apply -f k8s/03-ingress.yaml
   └─ kubectl rollout status deployment/todolist-app
   └─ kubectl wait --for=condition=Ready certificate/todolist-tls
   └─ curl --fail https://share-task.xyz/health/live/

5. Post Actions
   └─ docker system prune (cleanup)
   └─ Print application URLs
```

#### Step 6.3: How to Trigger Pipeline
```bash
# Manually in Jenkins UI
# OR
# Automatically when pushing to main branch:
git push origin main
```

---

## Technology Stack

| Layer | Technology | Purpose |
|-------|--------|----|
| **Frontend** | HTML/CSS/JavaScript | User interface |
| **Backend** | Django (Python) | Application logic |
| **Database** | PostgreSQL | Data persistence |
| **Cache** | Redis | Session/cache storage |
| **Container** | Docker | Application packaging |
| **Orchestration** | Kubernetes (EKS) | Container management |
| **Ingress** | NGINX | Load balancing & routing |
| **SSL/TLS** | cert-manager + Let's Encrypt | HTTPS certificates |
| **DNS** | AWS Route 53 | Domain name resolution |
| **CI/CD** | Jenkins | Automation pipeline |
| **Registry** | AWS ECR | Docker image storage |
| **Observability** | Prometheus + Grafana | Monitoring & metrics |

---

## Key Components Explained

### 1. Kubernetes Deployment (01-deployment.yaml)
```yaml
spec:
  replicas: 2                 # Run 2 instances for high availability
  strategy:
    type: RollingUpdate       # New pods replace old ones gradually
    rollingUpdate:
      maxUnavailable: 0       # Always maintain at least 1 pod running
      maxSurge: 1             # Can create 1 extra pod during update
```

**Why?** 
- Ensures zero downtime during updates
- If one pod crashes, the other handles traffic

### 2. Init Containers (Database Migration)
```yaml
initContainers:
- name: db-migrate
  command: ["python", "manage.py", "migrate"]
- name: static-collect
  command: ["python", "manage.py", "collectstatic"]
```

**Why?**
- Run setup tasks before app starts
- Ensures database schema is up-to-date
- Collects static files (CSS, JS, images)

### 3. Health Checks
```yaml
livenessProbe:           # Is app running?
readinessProbe:          # Is app ready for traffic?
startupProbe:            # Did app start successfully?
```

**Why?**
- Kubernetes automatically restarts unhealthy pods
- Routes traffic only to healthy pods
- Prevents cascading failures

### 4. Resource Limits
```yaml
resources:
  requests:
    cpu: 250m            # Guaranteed minimum CPU
    memory: 512Mi        # Guaranteed minimum memory
  limits:
    cpu: 500m            # Maximum CPU allowed
    memory: 1024Mi       # Maximum memory allowed
```

**Why?**
- Prevents one pod from starving others
- Scheduler can pack more pods efficiently
- Avoids resource exhaustion

---

## Deployment Process Detailed

### Full End-to-End Flow

```
1. Developer pushes code
   ↓
2. GitHub webhook triggers Jenkins
   ↓
3. Jenkins clones code
   ↓
4. Docker builds image
   ↓
5. Image pushed to ECR
   ↓
6. Jenkins connects to EKS
   ↓
7. Applies Kubernetes manifests
   ↓
8. Kubernetes pulls image from ECR
   ↓
9. Creates new pods with new image
   ↓
10. Old pods terminate gradually (rolling update)
   ↓
11. Health checks verify new pods are ready
   ↓
12. TLS certificate validated automatically
   ↓
13. HTTPS endpoint becomes live
   ↓
14. Smoke test checks /health/live/
   ↓
15. Jenkins marks deployment as SUCCESS
```

---

## Troubleshooting

### Problem 1: Pod stuck in CrashLoopBackOff

**Symptom:**
```
kubectl get pods -n todolist
# Shows STATUS: CrashLoopBackOff
```

**Solution:**
```bash
# Check logs
kubectl logs -n todolist POD_NAME

# Look for:
# - Missing environment variables
# - Database connection errors
# - Import errors in Python code

# Fix issue in code, push to GitHub, Jenkins reruns
```

### Problem 2: Certificate not issuing (SSL Error)

**Symptom:**
```
SSL_ERROR_UNRECOGNIZED_NAME_ALERT
```

**Solution:**
```bash
# Check certificate status
kubectl get certificate -n todolist
kubectl describe certificate -n todolist todolist-tls

# Verify DNS is pointing to ingress
dig +short NS share-task.xyz
dig +short A share-task.xyz

# Reset certificate
kubectl delete certificate -n todolist todolist-tls
# It will re-create automatically
```

### Problem 3: Pod can't pull image from ECR

**Symptom:**
```
ImagePullBackOff
```

**Solution:**
```bash
# Create ECR image pull secret
aws ecr get-authorization-token --region ap-south-1 \
  | jq -r '.authorizationData[0].authorizationToken' \
  | base64 -d

# Verify image exists
aws ecr describe-images \
  --repository-name share-task-web \
  --region ap-south-1
```

### Problem 4: Application URL not accessible

**Symptom:**
```
Connection refused or timeout
```

**Solution:**
```bash
# Check ingress
kubectl get ingress -n todolist

# Check service
kubectl get svc -n todolist

# Check pods
kubectl get pods -n todolist

# Test directly inside pod
kubectl exec -it POD_NAME -n todolist -- curl http://localhost:8000/
```

---

## Common Commands Reference

```bash
# Pod Management
kubectl get pods -n todolist                    # List pods
kubectl describe pod POD_NAME -n todolist       # Get pod details
kubectl logs POD_NAME -n todolist               # View pod logs
kubectl delete pod POD_NAME -n todolist         # Delete pod (recreates)
kubectl exec -it POD_NAME -n todolist -- bash  # SSH into pod

# Deployment Management
kubectl get deployment -n todolist              # List deployments
kubectl describe deploy todolist-app -n todolist
kubectl set image deploy/todolist-app \
  todolist-app=NEW_IMAGE_URL -n todolist      # Update image
kubectl rollout status deploy/todolist-app -n todolist

# Service & Ingress
kubectl get svc -n todolist                     # List services
kubectl get ingress -n todolist                 # List ingress rules
kubectl describe svc todolist-service -n todolist

# Certificate
kubectl get certificate -n todolist             # List certificates
kubectl describe certificate todolist-tls -n todolist

# Debugging
kubectl describe nodes                          # Node health
kubectl top nodes                               # Node resource usage
kubectl top pods -n todolist                    # Pod resource usage
```

---

## Key Takeaways

1. **Local Development** → **Docker Container** → **ECR Registry** → **EKS Deployment**
2. **Kubernetes manages** container deployment, scaling, and self-healing
3. **Ingress routes** HTTPS traffic from internet to pods
4. **Jenkins pipeline** automates the entire build-deploy process
5. **Health checks** ensure only healthy pods receive traffic
6. **Resource limits** prevent pod starvation
7. **Rolling updates** provide zero-downtime deployments
8. **Certificate management** is automated via cert-manager

---

## Next Steps for Production

1. Set up monitoring with Prometheus & Grafana
2. Configure backup strategy for database
3. Setup log aggregation (CloudWatch Logs)
4. Configure auto-scaling based on metrics
5. Setup alerts for pod failures
6. Regular security audits and updates
7. Disaster recovery plan
8. Load testing before production launch

