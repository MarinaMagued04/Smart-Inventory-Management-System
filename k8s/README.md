# Kubernetes deployment

Deploys the full stack to the `smart-inventory` namespace:

| Component | Kind | Replicas | Notes |
|---|---|---|---|
| db | StatefulSet + headless Service | 1 | postgres:16, 1Gi PVC, credentials from Secret `db-credentials` |
| inventory | Deployment + Service + HPA | 2 to 5 | scales on CPU (70%), probes on `/health` |
| alerts | Deployment + Service | 1 (fixed) | in-memory state, so it must stay at 1 replica (`Recreate` strategy) |
| dashboard | Deployment + NodePort Service | 2 | Nginx, exposed on node port 30080 |

The Service names `db`, `inventory` and `alerts` must not change: `dashboard/nginx.conf`,
`DB_HOST` and `INVENTORY_URL` depend on them.

## Run locally with kind

Run from the repo root.

```bash
# 1. Create a cluster (once)
kind create cluster --name sims

# 2. Build the images and load them into the cluster
docker build -t inventory:dev ./services/inventory
docker build -t alerts:dev    ./services/alerts
docker build -t dashboard:dev ./dashboard
kind load docker-image inventory:dev alerts:dev dashboard:dev --name sims

# 3. Deploy
kubectl apply -k k8s/
kubectl get pods -n smart-inventory -w     # wait until all are Running and READY

# 4. Open the dashboard
kubectl port-forward -n smart-inventory svc/dashboard 8080:80
# then open http://localhost:8080
```

A few `inventory` restarts at the start are normal: it waits for Postgres and restarts until the database is ready.

## Checks

```bash
# API through the dashboard's Nginx
curl -s localhost:8080/api/inventory/items
curl -X POST localhost:8080/api/inventory/items -H 'Content-Type: application/json' \
     -d '{"name":"keyboard","quantity":5,"threshold":10}'
sleep 12
curl -s localhost:8080/api/alerts/alerts          # keyboard should appear

# Data survives a pod restart (it lives on the PVC)
kubectl delete pod -n smart-inventory db-0
kubectl get pods -n smart-inventory -w
curl -s localhost:8080/api/inventory/items

# Self-healing: delete a pod, a new one replaces it
kubectl delete pod -n smart-inventory -l app=inventory --wait=false
kubectl get pods -n smart-inventory

# Manual scaling
kubectl scale deployment/inventory -n smart-inventory --replicas=4
```

## Autoscaling (HPA)

The HPA needs metrics-server. k3s includes it; kind does not:

```bash
kubectl apply -f https://github.com/kubernetes-sigs/metrics-server/releases/latest/download/components.yaml
kubectl patch deployment metrics-server -n kube-system --type=json \
  -p='[{"op":"add","path":"/spec/template/spec/containers/0/args/-","value":"--kubelet-insecure-tls"}]'

kubectl get hpa -n smart-inventory -w    # TARGETS should change from <unknown> to a percentage
```

Generate load in another terminal:

```bash
kubectl run load -n smart-inventory --rm -it --image=busybox --restart=Never -- \
  sh -c 'while true; do wget -q -O- http://inventory:5000/items >/dev/null; done'
```

## Rolling update and rollback

```bash
kubectl set image deployment/inventory -n smart-inventory inventory=inventory:v2
kubectl rollout status deployment/inventory -n smart-inventory
kubectl rollout history deployment/inventory -n smart-inventory
kubectl rollout undo deployment/inventory -n smart-inventory
```

## For other team members

- **CI/CD (Jenkins):** deploy stage, after the images are pushed to the registry:
  ```bash
  cd k8s
  kustomize edit set image inventory=<REGISTRY>/inventory:$BUILD_NUMBER \
                           alerts=<REGISTRY>/alerts:$BUILD_NUMBER \
                           dashboard=<REGISTRY>/dashboard:$BUILD_NUMBER
  kubectl apply -k .
  kubectl rollout status deployment/inventory -n smart-inventory --timeout=120s
  ```
  Jenkins needs a kubeconfig stored as a credential.
- **Infrastructure (Terraform/Ansible):** the node's security group must allow TCP 30080 for the dashboard.
  If images come from ECR, the k3s node needs an IAM role with ECR read access plus a credential provider,
  or an `imagePullSecret` refreshed every 12 hours.
- **Monitoring (Prometheus):** the inventory and alerts pods carry `prometheus.io/scrape`, `prometheus.io/port`
  and `prometheus.io/path` annotations for pod discovery.

## On the real cluster

Don't use the committed `db/secret.yaml` values. Remove it from `kustomization.yaml` and create the Secret directly:

```bash
kubectl create namespace smart-inventory
kubectl create secret generic db-credentials -n smart-inventory \
  --from-literal=POSTGRES_USER=inventory \
  --from-literal=POSTGRES_PASSWORD='<strong-password>' \
  --from-literal=POSTGRES_DB=inventory
```
