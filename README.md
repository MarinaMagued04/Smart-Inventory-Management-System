# Smart Inventory Management System

## 1. Project Name

Smart Inventory Management System

## 2. Project Idea

Businesses often track inventory inefficiently, which leads to stock-outs or overstocking. This project is a system that tracks inventory in real time, raises alerts when stock is low, and shows managers a web dashboard. The focus is on DevOps automation: containerized microservices, a CI/CD pipeline, Kubernetes deployment, infrastructure as code (Terraform and Ansible on AWS), and monitoring with Prometheus and Grafana.

## 3. Team Members

| Name | 
|---|---|---|
| <Marina Magued Darwich> | 
| <Shahd Ashraf> |
| <Mariem Mohamed> | 
| <Shrouk Gamal> |
| <Mohamed Ahmed Ibrahim Ouda> |
| <Mohamed Ayman Mohamed ElSayad> |

## 4. Work Plan

| Phase | Task | Status |
|---|---|---|
| 1 | Inventory service (Flask + Postgres), Dockerized | Done |
| 2 | Alert service for low stock | Done |
| 3 | Web dashboard served by Nginx | Done |
| 4 | Jenkins CI pipeline (build and smoke test) | Done |
| 5 | Terraform: AWS VPC, EC2, S3, ECR | Planned |
| 6 | Push images to ECR from Jenkins | Planned |
| 7 | Kubernetes deployment (scalable services) | Planned |
| 8 | Ansible server and service configuration | Planned |
| 9 | Prometheus and Grafana monitoring | Planned |
| 10 | Final testing, documentation and demo | Planned |

## 5. Roles and Responsibilities

| Member | Role | Responsibilities |
|---|---|---|
| <Marina Magued> | < Application and Docker> | Inventory, alert and dashboard services, Dockerfiles |
| <Marina Magued> | < CI/CD> | Jenkins pipeline, Git workflow |
| <Shahd Ashraf> |  <AWS Prep> |AWS|
| <Mohamed Ahmed Ibrahim Ouda> | < Infrastructure> | Terraform and Ansible on AWS |
| <Shrouk Gamal> | < Kubernetes > |Kubernetes manifest |
| <Mariem Mohamed>| <Monitoring> |Prometheus and Grafana |
| <Mohamed Ayman>|<Presentation>| 

## 6. KPIs

| KPI | Target |
|---|---|
| Pipeline success rate | 90% or more of builds pass |
| Build and test time | Under 10 minutes per run |
| Deployment | Fully automated, no manual steps after a push |
| Low-stock alert delay | Alert raised within 15 seconds of stock dropping below the threshold |
| Service availability | All services pass their `/health` checks |
| Infrastructure reproducibility | The full AWS setup is created with `terraform apply` from scratch |
| Scalability | Services scale to multiple replicas on Kubernetes |
| Monitoring coverage | System, container and business metrics visible in Grafana |

## 7. Instructor

<ENG. Ahmed Gamil>, <DevOps  YAT763B_CAI5_SWD1_S1_DEPI5>

## 8. Project Files

    smart-inventory/
    |-- services/
    |   |-- inventory/        Inventory API (Flask), Dockerfile, requirements
    |   `-- alerts/           Low-stock alert service
    |-- dashboard/            Web dashboard, Nginx config, Dockerfile
    |-- jenkins/              Custom Jenkins image (Docker and AWS CLI)
    |-- k8s/                  Kubernetes manifests
    |-- terraform/            AWS infrastructure (VPC, EC2, S3, ECR)
    |-- ansible/              Server and service configuration
    |-- docker-compose.yml    Local run of all services
    |-- Jenkinsfile           CI/CD pipeline
    `-- README.md

## Run Locally

    docker compose up --build -d

Then open http://localhost:8080.

## Tools

Jenkins, Docker, Kubernetes, Prometheus, Grafana, Ansible, Terraform, AWS (EC2, S3, VPC), Nginx, Git.
