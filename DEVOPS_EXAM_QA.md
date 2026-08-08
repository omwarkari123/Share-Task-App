# DevOps Complete Q&A - Exam Preparation Guide

## Table of Contents
1. [Docker Fundamentals](#docker-fundamentals)
2. [Kubernetes Basics](#kubernetes-basics)
3. [AWS Services](#aws-services)
4. [CI/CD Pipeline](#cicd-pipeline)
5. [Networking & DNS](#networking--dns)
6. [Monitoring & Logging](#monitoring--logging)
7. [Security](#security)
8. [Troubleshooting](#troubleshooting)

---

## Docker Fundamentals

### Q1: What is Docker and why do we use it?

**Answer:**
Docker is a containerization platform that packages your entire application (code, runtime, dependencies) into a standardized unit called a container.

**Why use Docker?**
- **Consistency**: Works same on developer laptop, QA server, and production
- **Isolation**: Each container runs independently - no conflicts
- **Efficiency**: Lightweight compared to virtual machines
- **Scalability**: Easy to create multiple instances
- **Portability**: Run anywhere - Linux, Windows, Mac, AWS, GCP

**Simple analogy:**
```
Virtual Machine = Full shipping container (includes engine, cabin, everything)
Docker Container = Shipping box that uses the ship's engine (lightweight)
```

---

### Q2: What's the difference between Docker Image and Docker Container?

**Answer:**

| Aspect | Image | Container |
|--------|-------|-----------|
| **Definition** | Blueprint/template | Running instance |
| **State** | Static (doesn't change) | Dynamic (can be modified) |
| **Size** | Large (100MB-1GB) | Uses only resources needed |
| **Analogy** | Class in programming | Object/instance of class |
| **Example** | `ubuntu:20.04` | Running Ubuntu instance |

**Example:**
```bash
docker build -t my-app:1.0 .              # Creates IMAGE
docker run -d --name app-instance my-app:1.0  # Creates CONTAINER from IMAGE
docker run -d --name app-instance2 my-app:1.0 # Can run multiple containers from same image
```

---

### Q3: What is a Dockerfile and what are key commands?

**Answer:**
Dockerfile is a text file with instructions to build a Docker image.

**Key Commands:**

```dockerfile
FROM baseimage:tag          # Start from a base image
WORKDIR /app               # Set working directory
COPY source destination    # Copy files from host to container
RUN command                # Execute command in container (during build)
EXPOSE port               # Document which port app listens on
ENV key=value             # Set environment variable
CMD ["command"]           # Default command when container starts
ENTRYPOINT ["command"]    # Configure container as executable
USER username             # Run as specific user (not root - security)
```

**Real Example:**
```dockerfile
FROM python:3.12-slim                          # Start with Python
WORKDIR /app                                    # Set working directory
COPY requirements.txt .                         # Copy requirements file
RUN pip install -r requirements.txt             # Install dependencies (one layer)
COPY todolist/ .                                # Copy application code
RUN useradd -m app                              # Create non-root user
USER app                                        # Switch to non-root user
EXPOSE 8000                                     # App listens on port 8000
CMD ["python", "manage.py", "runserver"]      # Start command
```

---

### Q4: What are Docker layers and why do they matter?

**Answer:**
Each command in Dockerfile creates a layer. Layers are stacked on top of each other.

**Why layers matter?**
- **Caching**: If layer hasn't changed, Docker reuses it (faster builds)
- **Size**: Only changed layers are rebuilt
- **Efficiency**: Multiple images can share layers

**Example with caching:**
```dockerfile
FROM python:3.12-slim           # LAYER 1 (unchanged, reused)
WORKDIR /app                    # LAYER 2 (unchanged, reused)
COPY requirements.txt .         # LAYER 3 (if unchanged, reused)
RUN pip install -r ...          # LAYER 4 (if requirements unchanged, reused)
COPY todolist/ .                # LAYER 5 (changes often, rebuild from here)
```

**Optimization:**
```bash
# Bad: Changes source code frequently, invalidates all layers
COPY . .                        # Copies everything
RUN pip install -r requirements.txt

# Good: Separate stable dependencies from changing code
COPY requirements.txt .         # Stable - cached
RUN pip install -r requirements.txt  # Runs less often
COPY todolist/ .                # Changes often - only this rebuilds
```

---

### Q5: How do you push an image to a Docker Registry?

**Answer:**
```bash
# Step 1: Login to registry (AWS ECR example)
aws ecr get-login-password --region ap-south-1 | \
docker login --username AWS --password-stdin \
  782696281574.dkr.ecr.ap-south-1.amazonaws.com

# Step 2: Tag image with registry URL
docker tag my-app:1.0 \
  782696281574.dkr.ecr.ap-south-1.amazonaws.com/share-task-web:1.0

# Step 3: Push to registry
docker push 782696281574.dkr.ecr.ap-south-1.amazonaws.com/share-task-web:1.0

# Step 4: Verify in registry
aws ecr describe-images \
  --repository-name share-task-web \
  --region ap-south-1
```

---

## Kubernetes Basics

### Q6: What is Kubernetes and what problems does it solve?

**Answer:**
Kubernetes (K8s) is a container orchestration platform that automates deployment, scaling, and management of containerized applications.

**Problems it solves:**
```
❌ Problem: Manual container management is tedious
✅ Kubernetes: Automates deployment across multiple machines

❌ Problem: Container crashes - app goes down
✅ Kubernetes: Auto-restarts failed containers

❌ Problem: Traffic spikes - need more instances
✅ Kubernetes: Auto-scales pods based on metrics

❌ Problem: Updating without downtime is complex
✅ Kubernetes: Rolling updates - zero downtime

❌ Problem: Managing storage is complicated
✅ Kubernetes: Persistent volumes handle storage

❌ Problem: Load balancing is manual
✅ Kubernetes: Service handles load balancing
```

---

### Q7: What is a Kubernetes Pod?

**Answer:**
Pod is the smallest unit in Kubernetes - it's a wrapper around one or more containers.

**Key points:**
- Usually contains **1 container** (sometimes 2 for sidecar patterns)
- Containers in a pod share network namespace (same IP address)
- Ephemeral - can be created/destroyed frequently
- Not directly managed by users (managed by Deployment)

**Example:**
```bash
# Pod with 1 container
Pod (IP: 10.0.2.100)
  └─ Container: Django app (port 8000)

# Pod with 2 containers (sidecar pattern)
Pod (IP: 10.0.2.101)
  ├─ Container: Django app (port 8000)
  └─ Container: Logging sidecar (port 5000)
  # Both accessible via 10.0.2.101
```

---

### Q8: What is a Kubernetes Deployment?

**Answer:**
Deployment is a higher-level abstraction that manages ReplicaSets, which manage Pods.

**Why use Deployments instead of direct Pods?**
```
Direct Pods:
  - If pod crashes, nothing restarts it
  - Manual updates = downtime
  - No scaling

Deployments:
  ✓ Auto-restarts failed pods
  ✓ Rolling updates = zero downtime
  ✓ Auto-scaling capability
  ✓ Version history & rollback
```

**Example Deployment:**
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: todolist-app
spec:
  replicas: 2                    # Run 2 pods
  selector:
    matchLabels:
      app: todolist-app
  template:
    metadata:
      labels:
        app: todolist-app
    spec:
      containers:
      - name: app
        image: share-task-web:61
        ports:
        - containerPort: 8000
        resources:
          requests:
            memory: "512Mi"      # Minimum guaranteed
            cpu: "250m"
          limits:
            memory: "1024Mi"     # Maximum allowed
            cpu: "500m"
```

---

### Q9: What are Kubernetes Services and why do we need them?

**Answer:**
Service is a stable IP address and DNS name for accessing pods. Pods are ephemeral (created/destroyed), but Service provides consistent access.

**Why needed?**
```
❌ Without Service:
  - Pod created at IP 10.0.2.100
  - User accesses 10.0.2.100
  - Pod crashes, new pod created at 10.0.2.101
  - User's connection breaks!

✅ With Service:
  - Service has stable IP: 172.20.173.80
  - User accesses Service IP
  - Pod crashes and restarts
  - Service automatically routes to new pod
  - User doesn't notice!
```

**Types of Services:**

```yaml
# 1. ClusterIP (default)
- Accessible only inside cluster
- Internal communication
- Example: Database service accessed by app pods

# 2. NodePort
- Accessible from outside cluster
- Range: 30000-32767
- Example: NodePort 30080 = can access on any node:30080

# 3. LoadBalancer
- AWS creates Load Balancer automatically
- External IP automatically assigned
- Example: AWS creates NLB with public IP

# 4. ExternalName
- Points to external DNS name
- Example: Point to managed database
```

---

### Q10: What is Kubernetes Ingress?

**Answer:**
Ingress is layer 7 (application) load balancer - routes HTTP/HTTPS traffic based on hostname and path.

**Ingress vs Service:**
```
Service (Layer 4 - TCP/UDP):
  - Routes based on IP and port
  - Works for any protocol

Ingress (Layer 7 - HTTP/HTTPS):
  - Routes based on hostname and URL path
  - Terminates TLS/SSL
  - More efficient for web apps
```

**Example:**
```yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: todolist-ingress
  annotations:
    cert-manager.io/cluster-issuer: letsencrypt-prod
spec:
  ingressClassName: nginx
  tls:
  - hosts:
    - share-task.xyz
    secretName: todolist-tls
  rules:
  - host: share-task.xyz
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: todolist-service
            port:
              number: 80
```

**How it works:**
```
User: curl https://share-task.xyz/
  ↓
DNS resolves to Ingress IP
  ↓
Ingress Controller (NGINX) receives request
  ↓
Checks TLS certificate (Let's Encrypt)
  ↓
Matches hostname "share-task.xyz"
  ↓
Routes to Service "todolist-service" port 80
  ↓
Service round-robins to available pods
  ↓
Pod handles request
```

---

### Q11: What are Kubernetes ConfigMaps and Secrets?

**Answer:**

| Aspect | ConfigMap | Secret |
|--------|-----------|--------|
| **Purpose** | Non-sensitive config | Sensitive data |
| **Encoding** | Plain text | Base64 (not encrypted by default) |
| **Use Cases** | Database host, app settings | Passwords, API keys, tokens |
| **Size Limit** | 1MB | 1MB |
| **Best Practice** | Use freely | Use external vault for production |

**Example:**
```yaml
# ConfigMap
apiVersion: v1
kind: ConfigMap
metadata:
  name: django-config
data:
  DEBUG: "false"
  DATABASE_HOST: "postgres-service"
  LOG_LEVEL: "INFO"

---
# Secret
apiVersion: v1
kind: Secret
metadata:
  name: django-secrets
type: Opaque
data:
  DATABASE_PASSWORD: cGFzc3dvcmQxMjM=  # base64 encoded
  SECRET_KEY: c3VwZXJzZWNyZXRrZXk=
```

**Using in Pod:**
```yaml
containers:
- name: app
  image: django-app
  envFrom:
  - configMapRef:
      name: django-config
  - secretRef:
      name: django-secrets
```

---

### Q12: What are Kubernetes Health Checks?

**Answer:**
Health checks verify if pod is running correctly and ready for traffic.

**Three types:**

```yaml
# 1. Startup Probe - Is app starting successfully?
startupProbe:
  httpGet:
    path: /health/startup/
    port: 8000
  initialDelaySeconds: 10
  periodSeconds: 10
  failureThreshold: 12         # Max 12 failures before giving up
  # Total time: 10 + (10 * 12) = 130 seconds

# 2. Liveness Probe - Is app still running?
livenessProbe:
  httpGet:
    path: /health/live/
    port: 8000
  initialDelaySeconds: 30
  periodSeconds: 10
  failureThreshold: 3           # 3 failures = restart pod

# 3. Readiness Probe - Is app ready for traffic?
readinessProbe:
  httpGet:
    path: /health/ready/
    port: 8000
  initialDelaySeconds: 10
  periodSeconds: 5
  failureThreshold: 3           # 3 failures = remove from load balancer
```

**What Kubernetes does:**
```
Startup Probe FAILS repeatedly
  → Pod never becomes ready
  → Marked as CrashLoopBackOff
  → Administrator investigates logs

Liveness Probe FAILS
  → Pod is stuck/unhealthy
  → Kubernetes kills and restarts it

Readiness Probe FAILS
  → Pod is temporarily busy
  → Kubernetes removes it from load balancer
  → But doesn't kill it (waits for recovery)
```

---

## AWS Services

### Q13: What is AWS EKS (Elastic Kubernetes Service)?

**Answer:**
EKS is AWS's managed Kubernetes service. AWS manages the Kubernetes control plane, you manage worker nodes.

**EKS vs Self-managed Kubernetes:**

```
Self-managed (painful):
  ❌ Manage Kubernetes API servers yourself
  ❌ Update Kubernetes versions manually
  ❌ Fix control plane issues
  ❌ High availability setup complex
  ❌ Requires K8s expertise

EKS (managed):
  ✅ AWS manages control plane (highly available)
  ✅ Automatic security patches
  ✅ Easy version upgrades
  ✅ CloudFormation/Terraform support
  ✅ One click setup
  ❌ Costs more than self-managed
```

---

### Q14: What is AWS ECR (Elastic Container Registry)?

**Answer:**
ECR is private Docker image registry managed by AWS. Like Docker Hub but on AWS.

**Why ECR instead of Docker Hub?**
```
Docker Hub:
  - Public images = security risk
  - Need authentication for private images
  - Different billing model

AWS ECR:
  ✅ Private by default
  ✅ Integrated with IAM (fine-grain permissions)
  ✅ Integrated with EKS
  ✅ Pay for storage used
  ✅ Lifecycle policies (auto-delete old images)
```

**Workflow:**
```bash
# Create repository
aws ecr create-repository --repository-name share-task-web

# Login
aws ecr get-login-password | docker login --username AWS ...

# Push image
docker tag app:1.0 ACCOUNT.dkr.ecr.REGION.amazonaws.com/share-task-web:1.0
docker push ACCOUNT.dkr.ecr.REGION.amazonaws.com/share-task-web:1.0

# EKS pulls from ECR
kubectl set image deploy/my-app app=ACCOUNT.dkr.ecr.REGION.amazonaws.com/share-task-web:1.0
```

---
    
### Q15: What is AWS Route 53?

**Answer:**
Route 53 is AWS's DNS (Domain Name System) service. Translates domain names to IP addresses.

**What it does:**
```
User: curl https://share-task.xyz/
  ↓
Route 53: Resolves share-task.xyz  
  ↓
Returns: 15.197.148.33 (ingress load balancer IP)
  ↓
User's browser connects to 15.197.148.33
  ↓
Load balancer forwards to EKS pods
```

**Types of records:**

```
A Record:        share-task.xyz → 15.197.148.33
AAAA Record:     IPv6 address
CNAME Record:    www.share-task.xyz → share-task.xyz
MX Record:       Mail server
NS Record:       Nameservers (which servers are authoritative)
TXT Record:      Text data (email verification, etc)
Alias Record:    AWS-specific (points to AWS resources)
```

**Example with Alias:**
```yaml
resource "aws_route53_record" "app" {
  zone_id = aws_route53_zone.main.zone_id
  name    = "share-task.xyz"
  type    = "A"
  
  alias {
    name                   = "ac652c5...elb.ap-south-1.amazonaws.com"
    zone_id                = "ZVDDRBQ08TROA"
    evaluate_target_health = true
  }
}
```

---

### Q16: What is AWS ALB/NLB (Load Balancer)?

**Answer:**
Load balancers distribute traffic across multiple instances.

**Types:**

```
NLB (Network Load Balancer) - Layer 4 (TCP/UDP)
  - Ultra high performance
  - Extreme low latency
  - Handles millions of requests/sec
  - Use for: Real-time apps, gaming, high frequency trading

ALB (Application Load Balancer) - Layer 7 (HTTP/HTTPS)
  - Intelligent routing
  - Hostname-based routing
  - Path-based routing
  - Use for: Web apps, REST APIs, microservices

CLB (Classic Load Balancer) - Layer 4/7
  - Older model
  - Limited features
  - Use for: Legacy apps
```

**How ingress uses load balancer:**
```yaml
# In Kubernetes, Ingress Controller creates AWS Load Balancer automatically
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: todolist-ingress
  annotations:
    # This tells AWS to create a load balancer
    kubernetes.io/ingress.class: "nginx"
```

---

## CI/CD Pipeline

### Q17: What is CI/CD and why is it important?

**Answer:**
CI/CD automates building, testing, and deploying code.

```
CI (Continuous Integration):
  - Developers push code frequently
  - Build runs automatically
  - Tests run automatically
  - Problems found early
  
CD (Continuous Deployment):
  - Passed tests automatically deploy
  - No manual deployment steps
  - Faster feedback loop
  - Reduce human errors
```

**Benefits:**
```
Without CI/CD:
  ❌ Developers manually test
  ❌ Manual deployments prone to errors
  ❌ Takes hours/days to release
  ❌ Team doesn't know if build works
  
With CI/CD:
  ✅ Automated testing
  ✅ Automated deployment
  ✅ Release in minutes
  ✅ Immediate feedback
  ✅ Confidence in code quality
```

---

### Q18: What is Jenkins and how does it work?

**Answer:**
Jenkins is open-source automation server that runs CI/CD pipelines.

**How Jenkins works:**
```
1. Developer pushes code
   ↓
2. GitHub webhook triggers Jenkins
   ↓
3. Jenkins runs pipeline (Jenkinsfile)
   ↓
4. Pipeline stages execute:
   - Checkout code
   - Build Docker image
   - Run tests
   - Push to ECR
   - Deploy to EKS
   ↓
5. If any stage fails, stop and notify
   ↓
6. If all pass, deployment complete
```

**Jenkinsfile example:**
```groovy
pipeline {
    agent any
    
    stages {
        stage('Build') {
            steps {
                sh 'docker build -t my-app:1.0 .'
            }
        }
        
        stage('Test') {
            steps {
                sh 'docker run my-app:1.0 pytest'
            }
        }
        
        stage('Push') {
            steps {
                sh 'docker push my-app:1.0 to registry'
            }
        }
        
        stage('Deploy') {
            steps {
                sh 'kubectl apply -f k8s/'
            }
        }
    }
    
    post {
        always {
            sh 'docker system prune -f'
        }
        success {
            echo "✅ Deployment Successful"
        }
        failure {
            echo "❌ Deployment Failed"
        }
    }
}
```

---

### Q19: What's the difference between declarative and scripted Jenkins pipelines?

**Answer:**

**Declarative Pipeline:**
```groovy
# Newer, recommended
# Simpler syntax
# Limited flexibility

pipeline {
    agent any
    stages {
        stage('Build') {
            steps {
                sh 'make build'
            }
        }
    }
}
```

**Scripted Pipeline:**
```groovy
# Older, powerful
# Complex syntax
# Full flexibility

node {
    stage('Build') {
        try {
            sh 'make build'
        } catch (exc) {
            echo "Build failed"
            throw exc
        }
    }
}
```

**When to use:**
- **Declarative**: 95% of cases (recommended)
- **Scripted**: Complex conditional logic, custom functions

---

## Networking & DNS

### Q20: Explain the OSI Model and which layers Kubernetes operates on

**Answer:**
OSI Model has 7 layers:

```
Layer 7: Application   (HTTP, HTTPS, DNS)
Layer 6: Presentation  (Encryption, compression)
Layer 5: Session       (Connection management)
Layer 4: Transport     (TCP, UDP)           ← Service
Layer 3: Network       (IP routing)
Layer 2: Data Link     (MAC addresses)
Layer 1: Physical      (Cables, signals)
```

**Kubernetes components:**
```
Service (ClusterIP/NodePort)        → Layer 4 (Transport)
  - Routes based on IP:Port
  - No awareness of HTTP/hostnames

Ingress                             → Layer 7 (Application)
  - Routes based on hostname and path
  - Understands HTTP/HTTPS
  - Can do TLS termination
  - Can route /api/* to one service, /static/* to another
```

---

### Q21: How does DNS resolution work?

**Answer:**
DNS resolution is hierarchical:

```
User query: What's the IP of share-task.xyz?
  ↓
1. Local cache check (browser, OS)
  ↓ (cache miss)
2. Recursive resolver (ISP DNS server)
  ↓
3. Root nameserver
  Query: "Where are .xyz nameservers?"
  Response: "Ask a.nic.xyz, b.nic.xyz..."
  ↓
4. TLD nameserver (.xyz registry)
  Query: "Where is share-task.xyz?"
  Response: "Ask ns-1416.awsdns-49.org, ..."
  ↓
5. Authoritative nameserver (Route 53)
  Query: "What's the IP of share-task.xyz?"
  Response: "15.197.148.33"
  ↓
6. Result returned to user
  ↓
7. Browser connects to 15.197.148.33
```

**Time saved by caching:**
```
TTL = Time To Live (how long to cache)

Example:
route53_record "app" {
  ttl = 300          # Cache for 300 seconds (5 minutes)
}

- First query: 5 steps above (slow)
- Queries within 5 min: Cache hit (instant)
- After 5 min: Cache expires, repeat process
```

---

## Monitoring & Logging

### Q22: What is Prometheus and what does it do?

**Answer:**
Prometheus is time-series database for metrics (monitoring data).

**What it collects:**
```yaml
# Metrics examples
container_memory_usage_bytes{pod="todolist-app-5f8k9"}
container_cpu_usage_seconds_total{container="app"}
http_requests_total{path="/health/live", status="200"}
http_request_duration_seconds{endpoint="/api/tasks"}
```

**How it works:**
```
1. Prometheus scrapes targets (pulls metrics)
2. Stores in time-series database
3. Queries with PromQL language
4. Integrates with Grafana for visualization
5. Alerts based on rules
```

**Example metric:**
```
# Query: What's memory usage of my app?
container_memory_usage_bytes{pod="todolist-app"}

# Result over time:
10:00 → 400MB
10:05 → 450MB
10:10 → 500MB (spike during request)
10:15 → 420MB (stabilized)
```

---

### Q23: What is Grafana and how does it relate to Prometheus?

**Answer:**
Grafana visualizes Prometheus data in dashboards.

```
Prometheus (stores data)
  ↑
  │
  ├─ Grafana (visualizes)
  │
  └─ Alerts (triggers notifications)
```

**Example dashboard:**
```
+─────────────────────────────────+
│ CPU Usage                       │
│ [████████░░░░░░░░░░░░░░] 45%   │
+─────────────────────────────────+

+─────────────────────────────────+
│ Memory Usage (Last 24h)         │
│ Line chart showing trend        │
│ Peak: 1.2GB, Current: 850MB    │
+─────────────────────────────────+

+─────────────────────────────────+
│ Requests/sec                    │
│ ┌──────────────────────────────┐│
│ │     ╱╲      ╱╲              ││
│ │    ╱  ╲    ╱  ╲         ╱╲  ││
│ │___╱    ╲__╱    ╲___    ╱  ╲_││
│ └──────────────────────────────┘│
│ Avg: 1500 req/s, Peak: 3200    │
+─────────────────────────────────+
```

---

### Q24: What are CloudWatch Logs and how to use them?

**Answer:**
CloudWatch Logs is AWS service for storing and analyzing logs.

**Workflow:**
```
1. Application writes logs to stdout/stderr
2. Container runtime captures logs
3. CloudWatch agent forwards to CloudWatch Logs
4. Logs stored in log groups
5. Can search, filter, analyze

# Example
kubectl logs pod-name -n todolist

# Shows output from pod (captured by Kubernetes)
INFO: Application started
INFO: Database connected
ERROR: Failed to fetch tasks
```

**CloudWatch advantages:**
```
✅ Centralized logging (all logs in one place)
✅ Search across all pods
✅ Real-time monitoring
✅ Alerts on errors
✅ Long-term retention
✅ Integration with other AWS services
```

---

## Security

### Q25: What is RBAC (Role-Based Access Control) in Kubernetes?

**Answer:**
RBAC controls who can access what in Kubernetes.

**Components:**

```
1. Role/ClusterRole
   - Defines permissions
   - Example: Can read pods, create pods, delete pods

2. RoleBinding/ClusterRoleBinding
   - Assigns role to user/service account
   - Example: User "john" gets "editor" role

3. User/Service Account
   - Who is requesting access
   - Users: Human developers
   - Service Accounts: Applications/pods
```

**Example:**
```yaml
# Role: Can do these actions
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata:
  name: pod-reader
rules:
- apiGroups: [""]
  resources: ["pods"]
  verbs: ["get", "list"]  # Can read pods

---
# RoleBinding: User "john" gets pod-reader role
apiVersion: rbac.authorization.k8s.io/v1
kind: RoleBinding
metadata:
  name: read-pods
roleRef:
  apiGroup: rbac.authorization.k8s.io
  kind: Role
  name: pod-reader
subjects:
- kind: User
  name: john@example.com
```

---

### Q26: What is TLS/SSL and HTTPS?

**Answer:**
TLS/SSL encrypts communication between client and server.

```
HTTP (Insecure):
  User → Server
  All data sent in plain text
  Attacker can read: passwords, data, etc

HTTPS (Secure - HTTP over TLS):
  User → TLS encryption → Server
  Data encrypted
  Only server can decrypt
  Attacker sees gibberish
```

**How HTTPS works:**
```
1. Browser connects to server
2. Server sends certificate (identity proof)
3. Browser verifies certificate (trusted CA?)
4. Agree on encryption method
5. Create encrypted tunnel
6. Send data securely

Certificate contains:
  - Domain name (share-task.xyz)
  - Public key
  - Expiry date
  - Issuer (Let's Encrypt, DigiCert, etc)
```

---

### Q27: What is cert-manager and why use Let's Encrypt?

**Answer:**
cert-manager automates TLS certificate management in Kubernetes.

**Without cert-manager:**
```
❌ Manually request certificate from Certificate Authority
❌ Certificate expires after 1 year
❌ Manually renew before expiry
❌ Manual certificate upload to your domain
❌ Repeat every year
```

**With cert-manager:**
```
✅ Automatic certificate request
✅ Automatic renewal 30 days before expiry
✅ Automatically update Kubernetes secret
✅ Fully automated - set and forget
```

**Let's Encrypt advantages:**
```
✅ Free (no per-certificate cost)
✅ Automatic renewal
✅ Works everywhere (all browsers trust it)
✅ Open source
✅ Industry standard

Rate limits:
- 50 certificates per domain per week
- Good for development and production
```

---

## Troubleshooting

### Q28: Pod is CrashLoopBackOff - how to debug?

**Answer:**
CrashLoopBackOff means pod keeps crashing and Kubernetes keeps restarting it.

**Steps:**
```bash
# 1. Check pod status
kubectl get pods -n todolist
# Shows: STATUS = CrashLoopBackOff

# 2. Describe pod for clues
kubectl describe pod POD_NAME -n todolist
# Look for: Container creation errors, exit codes

# 3. Check logs (most important)
kubectl logs POD_NAME -n todolist
# Shows last crash logs

# 4. If app created quickly, get previous logs
kubectl logs POD_NAME -n todolist --previous
# Shows logs from before crash

# 5. Check resource limits
kubectl describe pod POD_NAME -n todolist | grep -A 5 "Limits\|Requests"

# 6. Check events
kubectl get events -n todolist --sort-by='.lastTimestamp'
```

**Common causes:**
```
1. Import error in Python
   → Fix code, rebuild image, redeploy

2. Missing environment variable
   → Add to ConfigMap/Secret, restart pod

3. Database not running
   → Check database pod: kubectl get pods -n todolist | grep postgres

4. Out of memory
   → Increase memory limit in deployment

5. Application port conflict
   → Change port in deployment.yaml
```

---

### Q29: Ingress showing address but HTTPS not working - why?

**Answer:**
```
Ingress IP visible: ✅ (networking works)
HTTPS fails: ❌

Possible causes:

1. Certificate not issued yet
   kubectl get certificate -n todolist
   # Status should be READY: True

2. Certificate issued but secret missing
   kubectl get secret -n todolist todolist-tls
   # Should exist and have tls.crt and tls.key

3. Domain not pointing to ingress
   dig +short A share-task.xyz
   # Should return ingress IP
   
4. Firewall blocking HTTPS (port 443)
   curl -v https://domain.com
   # Check for timeout/connection refused

5. Force-ssl-redirect causing loop
   Remove or check nginx annotation
```

---

### Q30: How to check pod resource usage?

**Answer:**
```bash
# Check single pod memory/CPU
kubectl top pod POD_NAME -n todolist

# Check all pods
kubectl top pods -n todolist

# Check nodes
kubectl top nodes

# Example output:
NAME                CPU(cores)   MEMORY(bytes)
todolist-app-5f8k9  150m         512Mi
todolist-app-7gh3j  200m         620Mi

# m = millicores (1000m = 1 CPU)
# Mi = Mebibytes (1024 bytes)
```

**If metrics not available:**
```bash
# Metrics server needed
kubectl apply -f https://github.com/kubernetes-sigs/metrics-server/releases/latest/download/components.yaml

# Wait for metrics server to start
kubectl wait --for=condition=ready pod -l k8s-app=metrics-server -n kube-system --timeout=300s
```

---

## Quick Reference Table

| Concept | Simple Explanation | Real World Analogy |
|---------|-------------------|-------------------|
| **Docker** | Package app with all dependencies | Shipping container with everything inside |
| **Image** | Frozen template | Recipe for a dish |
| **Container** | Running instance of image | Cooked dish using the recipe |
| **Pod** | Smallest K8s unit (wrapper for container) | Worker in a factory |
| **Deployment** | Manages pods automatically | Factory manager assigning workers |
| **Service** | Stable IP for pods | Reception desk (stable number) |
| **Ingress** | Route external traffic | Security guard directing visitors |
| **ConfigMap** | App configuration | Settings file |
| **Secret** | Sensitive data | Password safe |
| **Namespace** | Virtual Kubernetes cluster | Department in company |
| **PersistentVolume** | Storage that survives pod deletion | File cabinet that remains after worker leaves |

---

## Final Exam Tips

1. **Understand the why, not just the how**
   - Why use Kubernetes? → Auto-scaling, self-healing
   - Why use multi-replica deployment? → High availability

2. **Get comfortable with kubectl**
   ```bash
   kubectl get all -n todolist      # See everything
   kubectl describe pod NAME         # Deep dive on pod
   kubectl logs POD -f               # Stream logs
   kubectl exec POD -- command       # Execute in pod
   ```

3. **Know the flow**
   Code → Docker → ECR → EKS → Ingress → HTTPS → Internet

4. **Read error messages carefully**
   - CrashLoopBackOff → Check logs
   - ImagePullBackOff → Check permissions/registry
   - Pending → Check resources available

5. **Practice these commands**
   - Scale deployment: `kubectl scale deploy/NAME --replicas=5`
   - Update image: `kubectl set image deploy/NAME app=NEW_IMAGE`
   - Check rollout: `kubectl rollout status deploy/NAME`
   - Rollback: `kubectl rollout undo deploy/NAME`

---

## Good Luck on Your Exam! 🎉

Remember:
- **Kubernetes solves scaling problems**
- **Docker solves consistency problems**
- **Jenkins solves automation problems**
- **AWS provides infrastructure**

All together = Production-ready application deployment!

