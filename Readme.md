# Kubernetes TLS Certificate Monitor

### 📌 Overview

This project is a Kubernetes-based TLS/SSL certificate monitoring solution that periodically checks certificate expiry for internal services (e.g., Hyperledger Fabric peers) and sends automated alerts via AWS SNS when certificates are nearing expiration.

It helps prevent service downtime and security risks caused by expired certificates.


### 🚀Features
```
🔍 Monitors TLS certificates for multiple Kubernetes services
⏳ Tracks certificate expiry dates in real time
🚨 Sends automated alerts via AWS SNS (Email/Subscriptions)
☸️ Fully Kubernetes CronJob-based scheduling
🔐 Supports private CA (e.g., Hyperledger Fabric CA)
📦 Lightweight Python-based implementation
📊 Easy to extend for Slack / Teams / SES notifications
```
### 🏗️ Architecture
```
Kubernetes CronJob
        │
        ▼
Python Certificate Checker
        │
        ├── Connects to target services (TLS handshake)
        ├── Extracts server certificate
        ├── Parses expiry date
        ▼
AWS SNS Topic
        ▼
Email / Subscribers (DevOps / Security Team)
```
### 📂 Project Structure
```
.
├── cert_check.py              # Main certificate monitoring script
├── Dockerfile                 # Container image definition
├── k8s-cronjob.yaml           # Kubernetes CronJob deployment
├── secret.yaml                # CA certificate secret (optional)
└── README.md                  # Documentation
```
### ⚙️ How It Works
- Kubernetes CronJob runs on a schedule (e.g., daily at 8 AM IST)
- Python script connects to each target service using TLS
- Retrieves and decodes the server certificate
- Calculates remaining validity period
- If threshold is breached:
- Sends alert via AWS SNS

#### Kubernetes Secret (CA Certificate)
Create secret:
`kubectl create secret generic ca-cert-secret --from-file=ca.crt=./ca.crt`

### 🧾 Configuration (Environment Variables)
| Variable         | Description                        |
| ---------------- | ---------------------------------- |
| `TARGETS`        | Comma-separated host:port list     |
| `THRESHOLD_DAYS` | Alert threshold (default: 45 days) |
| `SNS_TOPIC_ARN`  | AWS SNS topic ARN                  |
| `AWS_REGION`     | AWS region (default: us-east-2)    |


### 🚨 Alert Format

Example SNS notification:
```
🚨 TLS CERTIFICATE EXPIRY ALERT 🚨
The following certificates are nearing expiration:
🔴 HOST : peer0-adminorg.adminorg.svc:30000
   STATUS : EXPIRES IN 362 DAYS
   EXPIRY : 2027-03-22 15:32:00
🔴 HOST : peer1-adminorg.adminorg.svc:30000
   STATUS : EXPIRES IN 362 DAYS
   EXPIRY : 2027-03-22 15:57:00
⚠️ Recommended Action:
- Renew certificates before expiration
- Deploy updated certificates across services
- Verify installation after update
```