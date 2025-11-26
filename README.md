# Learn Kubernetes on Azure with Full Monitoring Stack

A complete learning environment for Kubernetes on Azure (AKS) with monitoring, observability, and a modern Kubernetes dashboard. Perfect for experimenting and understanding how all the pieces fit together. Deploy a fully configured cluster with a single command.

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              Internet / Users                                │
└─────────────────────────┬───────────────────────────────────────────────────┘
                          │
                          │ HTTPS/HTTP
                          │
┌─────────────────────────▼───────────────────────────────────────────────────┐
│                     Azure Load Balancer (Public IP)                          │
│                                                                               │
│  ┌────────────────────────────────────────────────────────────────────────┐ │
│  │              Nginx Ingress Controller (v1.14.0)                        │ │
│  │                                                                         │ │
│  │  Path-based Routing:                                                   │ │
│  │    /            → Kite Dashboard                                       │ │
│  │    /health      → Sample API                                           │ │
│  │    /grafana     → Grafana Dashboards                                   │ │
│  │    /prometheus  → Prometheus Metrics                                   │ │
│  └────────────────────────────────────────────────────────────────────────┘ │
└───────────────────────────────────────────────────────────────────────────────┘
                          │
          ┌───────────────┼───────────────┬───────────────┐
          │               │               │               │
┌─────────▼────────┐ ┌───▼──────────┐ ┌──▼──────────┐ ┌─▼─────────────┐
│   kube-system    │ │   default    │ │ monitoring  │ │ ingress-nginx │
│   namespace      │ │  namespace   │ │  namespace  │ │   namespace   │
│                  │ │              │ │             │ │               │
│ ┌──────────────┐ │ │ ┌──────────┐ │ │ ┌─────────┐ │ │               │
│ │ Kite         │ │ │ │ simple-  │ │ │ │Prometheu│ │ │               │
│ │ Dashboard    │ │ │ │ api      │ │ │ │s        │ │ │               │
│ │              │ │ │ │          │ │ │ │         │ │ │               │
│ │ • K8s Mgmt   │ │ │ │ • FastAPI│ │ │ │ • Metric│ │ │               │
│ │ • Monitoring │ │ │ │ • Health │ │ │ │   Store │ │ │               │
│ │ • RBAC UI    │ │ │ │   Check  │ │ │ │ • Query │ │ │               │
│ └──────────────┘ │ │ │          │ │ │ │   Engine│ │ │               │
│                  │ │ │ 3 Replicas│ │ │ └────▲────┘ │ │               │
│                  │ │ └──────────┘ │ │      │      │ │               │
│                  │ │              │ │      │      │ │               │
│                  │ │              │ │ ┌────┴────┐ │ │               │
│                  │ │              │ │ │ Grafana │ │ │               │
│                  │ │              │ │ │         │ │ │               │
│                  │ │              │ │ │ • Visual│ │ │               │
│                  │ │              │ │ │   ize   │ │ │               │
│                  │ │              │ │ │ • Alert │ │ │               │
│                  │ │              │ │ │ • PVC   │ │ │               │
│                  │ │              │ │ └─────────┘ │ │               │
│                  │ │              │ │             │ │               │
│                  │ │              │ │ ┌─────────┐ │ │               │
│                  │ │              │ │ │ Kube    │ │ │               │
│                  │ │              │ │ │ State   │ │ │               │
│                  │ │              │ │ │ Metrics │ │ │               │
│                  │ │              │ │ │         │ │ │               │
│                  │ │              │ │ │ •Cluster│ │ │               │
│                  │ │              │ │ │  Metrics│ │ │               │
│                  │ │              │ │ └─────────┘ │ │               │
└──────────────────┘ └──────────────┘ └─────────────┘ └───────────────┘
          │                  │                │
          └──────────────────┴────────────────┘
                             │
                   ┌─────────▼──────────┐
                   │  AKS Node Pool     │
                   │                    │
                   │  • 3 Nodes         │
                   │  • Standard_B2s    │
                   │  • Kubenet CNI     │
                   │  • Managed Identity│
                   └────────────────────┘

┌───────────────────────────────────────────────────────────────────────────┐
│                    Azure Container Registry (ACR)                          │
│                                                                             │
│  • simple-api:latest                                                       │
│  • Private registry attached to AKS                                        │
│  • Pull images without credentials                                         │
└───────────────────────────────────────────────────────────────────────────┘
```

## Features

- **One-Command Deployment**: Automated Python script deploys everything
- **Learning-Focused AKS Setup**: Managed Kubernetes cluster for experimentation
- **Full Monitoring Stack**:
  - Prometheus for metrics collection
  - Grafana for visualization
  - Kube State Metrics for cluster state
- **Modern Dashboard**: Kite for Kubernetes management
- **Ingress Configuration**: Nginx Ingress Controller with path-based routing examples
- **Sample Application**: FastAPI app demonstrating health checks and replicas
- **Container Registry**: Azure Container Registry integration example

## Prerequisites

Before deploying, ensure you have:

1. **Azure CLI** installed and configured
   ```bash
   az --version
   az login
   ```

2. **kubectl** installed
   ```bash
   kubectl version --client
   ```

3. **Python 3.8+** with requests library
   ```bash
   python3 --version
   python3 -m pip install requests
   ```

4. An active Azure subscription

## Quick Start

Deploy the entire stack with a single command:

```bash
python3 deploy_azure.py
```

The script will:
1. Detect your public IP (or ask for it)
2. Auto-generate unique resource names
3. Create all Azure resources (AKS, ACR, Resource Group)
4. Deploy monitoring stack (Prometheus, Grafana, Kube State Metrics)
5. Deploy Kite dashboard
6. Deploy sample FastAPI application
7. Configure ingress routing
8. Output all access URLs

### Interactive Configuration

The script asks only essential questions:

```
Azure region [westeurope]:
Number of nodes [3]:
Node VM size [Standard_B2s]:
Detected your public IP: 203.0.113.42
Use this IP for API server access? (y/n) [y]:
```

All resource names are auto-generated:
- Resource Group: `rg-aks-ml-<region>`
- AKS Cluster: `aks-ml-<region>`
- ACR: `acrml<hash><region>` (globally unique)

## Accessing Your Services

After deployment, access services via the LoadBalancer public IP:

| Service | URL | Credentials |
|---------|-----|-------------|
| Kite Dashboard | `http://<PUBLIC_IP>/` | Create on first visit |
| Grafana | `http://<PUBLIC_IP>/grafana` | admin / admin |
| Prometheus | `http://<PUBLIC_IP>/prometheus` | None |
| Sample API | `http://<PUBLIC_IP>/health` | None |

## Deploying Your Own Applications

### Step 1: Containerize Your Application

Create a Dockerfile for your application:

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Expose port
EXPOSE 5000

# Run application
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "5000"]
```

### Step 2: Build and Push to ACR

```bash
# Login to ACR (if not already logged in)
az acr login --name <your-acr-name>

# Build and push image
az acr build --registry <your-acr-name> --image myapp:v1 .
```

### Step 3: Create Kubernetes Manifests

Create `manifests/myapp-deployment.yaml`:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: myapp
  labels:
    app: myapp
spec:
  replicas: 3
  selector:
    matchLabels:
      app: myapp
  template:
    metadata:
      labels:
        app: myapp
    spec:
      containers:
      - name: myapp
        image: <your-acr-name>.azurecr.io/myapp:v1
        imagePullPolicy: IfNotPresent
        ports:
        - containerPort: 5000
        livenessProbe:
          httpGet:
            path: /health
            port: 5000
          initialDelaySeconds: 5
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /health
            port: 5000
          initialDelaySeconds: 5
          periodSeconds: 10
        resources:
          requests:
            cpu: 100m
            memory: 128Mi
          limits:
            cpu: 500m
            memory: 512Mi
```

Create `manifests/myapp-service.yaml`:

```yaml
apiVersion: v1
kind: Service
metadata:
  name: myapp
spec:
  selector:
    app: myapp
  ports:
    - protocol: TCP
      port: 5000
      targetPort: 5000
  type: ClusterIP
```

### Step 4: Add Ingress Route

Add to `manifests/ingress.yaml`:

```yaml
---
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: myapp
  namespace: default
spec:
  ingressClassName: nginx
  rules:
  - http:
      paths:
      - path: /myapp
        pathType: Prefix
        backend:
          service:
            name: myapp
            port:
              number: 5000
```

### Step 5: Deploy

```bash
kubectl apply -f manifests/myapp-deployment.yaml
kubectl apply -f manifests/myapp-service.yaml
kubectl apply -f manifests/ingress.yaml
```

Your app will be accessible at `http://<PUBLIC_IP>/myapp`

## Project Structure

```
.
├── deploy_azure.py              # Automated deployment script
├── Dockerfile                   # Multi-stage Dockerfile for sample API
├── api.py                       # FastAPI sample application
├── manifests/
│   ├── deployment.yaml          # Sample API deployment
│   ├── service.yaml             # Sample API service
│   └── ingress.yaml             # Ingress routing rules
├── grafana-deployment.yaml      # Grafana monitoring
├── prometheus-deployment.yaml   # Prometheus metrics
├── kube-state-metrics.yaml      # Cluster state metrics
└── README.md                    # This file
```

## Monitoring and Observability

### Prometheus

Prometheus automatically scrapes metrics from:
- Kubernetes API server
- Kubernetes nodes
- cAdvisor (container metrics)
- All pods with annotation `prometheus.io/scrape: "true"`

Access Prometheus:
```
http://<PUBLIC_IP>/prometheus
```

Example queries:
```promql
# CPU usage by pod
sum(rate(container_cpu_usage_seconds_total[5m])) by (pod)

# Memory usage by namespace
sum(container_memory_usage_bytes) by (namespace)

# HTTP request rate
rate(http_requests_total[5m])
```

### Grafana

Pre-configured with Prometheus datasource. Import dashboards:

1. Visit `http://<PUBLIC_IP>/grafana`
2. Login with `admin/admin`
3. Import dashboard by ID:
   - Kubernetes Cluster Monitoring: `315`
   - Node Exporter Full: `1860`
   - Pod Metrics: `6417`

### Kite Dashboard

Modern Kubernetes management interface:

- Real-time cluster monitoring
- Pod logs and shell access
- YAML editing and validation
- RBAC management
- Resource usage graphs

## Troubleshooting

### Check Pod Status

```bash
kubectl get pods --all-namespaces
```

### View Pod Logs

```bash
kubectl logs -n <namespace> <pod-name>
```

### Describe Resources

```bash
kubectl describe pod <pod-name>
kubectl describe svc <service-name>
kubectl describe ingress <ingress-name>
```

### Check Ingress Controller

```bash
kubectl get svc -n ingress-nginx
kubectl logs -n ingress-nginx deployment/ingress-nginx-controller
```

### Access Cluster

```bash
# Get cluster credentials
az aks get-credentials --resource-group <rg-name> --name <cluster-name>

# View cluster info
kubectl cluster-info
```

## Scaling

### Scale Application

```bash
kubectl scale deployment/<deployment-name> --replicas=5
```

### Scale AKS Cluster

```bash
az aks scale --resource-group <rg-name> --name <cluster-name> --node-count 5
```

## Cost Management

Approximate monthly costs (as of 2024):
- AKS Cluster (3 x Standard_B2s nodes): ~$75/month
- Load Balancer: ~$20/month
- ACR Basic: ~$5/month
- Storage: ~$5/month

**Total**: ~$105/month

To minimize costs:
1. Use smaller VM sizes (Standard_B2s is already cost-effective)
2. Scale down nodes when not in use
3. Delete cluster when not needed: `az group delete --name <rg-name>`

## Important Notes

This setup is designed for **learning and experimentation**, not production use.

The deployment includes basic security features:
- **API Server Authorization**: Only your IP can access the Kubernetes API
- **Private Registry**: ACR is attached with managed identity (no credentials)
- **Network Policies**: Kubenet CNI for network isolation
- **RBAC**: Role-based access control enabled by default

For production deployments, consider:
- Enable Azure Policy for Kubernetes
- Enable Azure Defender for Kubernetes
- Use Azure Key Vault for secrets
- Implement Pod Security Standards
- Set up proper backup and disaster recovery
- Configure autoscaling and resource limits
- Implement network policies
- Use private endpoints

## Cleanup

To delete all resources:

```bash
az group delete --name <resource-group-name> --yes --no-wait
```

This deletes:
- AKS cluster
- Azure Container Registry
- Load Balancer
- All associated networking resources
- Resource group

## Useful Commands

```bash
# View all resources
kubectl get all --all-namespaces

# View ingress details
kubectl get ingress --all-namespaces

# Get LoadBalancer IP
kubectl get svc -n ingress-nginx ingress-nginx-controller

# View cluster nodes
kubectl get nodes -o wide

# Port forward a service (for debugging)
kubectl port-forward svc/<service-name> 8080:80

# Execute command in pod
kubectl exec -it <pod-name> -- /bin/bash

# View resource usage
kubectl top nodes
kubectl top pods --all-namespaces
```

## Next Steps

1. **Configure Grafana Dashboards**: Import community dashboards or create custom ones
2. **Set Up Alerts**: Configure Prometheus AlertManager for notifications
3. **Enable Autoscaling**: Configure Horizontal Pod Autoscaler (HPA)
4. **Add Persistent Storage**: Use Azure Disk or Azure Files for stateful apps
5. **Implement GitOps**: Use ArgoCD or Flux for declarative deployments
6. **Set Up CI/CD**: Integrate with GitHub Actions or Azure DevOps

## Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.

## License

MIT License - feel free to use this for any project.

## Resources

- [Azure Kubernetes Service (AKS)](https://learn.microsoft.com/en-us/azure/aks/)
- [Kubernetes Documentation](https://kubernetes.io/docs/)
- [Prometheus Documentation](https://prometheus.io/docs/)
- [Grafana Documentation](https://grafana.com/docs/)
- [Nginx Ingress Controller](https://kubernetes.github.io/ingress-nginx/)
- [Kite Dashboard](https://github.com/zxh326/kite)
