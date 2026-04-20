# Multi-Region DR Architecture for Payment Systems

## Project Overview
This project implements a comprehensive multi-region disaster recovery architecture for payment systems on AWS. All 7 parts are COMPLETED!

## Student Deliverables - ALL PARTS COMPLETED ✅

### Part 1: Architecture Design
**Status**: ✅ Completed
- Multi-region DR architecture evaluation (active-active vs active-passive)
- Cost estimation and comparison
- Files:
  - `architecture/architecture_evaluation.py`
  - `architecture/cost_estimator.py`

### Part 2: Database Replication
**Status**: ✅ Completed
- Aurora PostgreSQL cross-region replication (Global Database vs Read Replica)
- DynamoDB cross-region replication (Global Tables V2 vs CRR)
- Files:
  - `database/aurora_replication.py`
  - `database/dynamodb_replication.py`

### Part 3: Cache & Messaging
**Status**: ✅ Completed
- ElastiCache Redis cross-region replication (Global Datastore vs Read Replica)
- Kafka cross-region partition replication (MirrorMaker 2.0 vs Cluster Linking)
- Files:
  - `cache_messaging/redis_replication.py`
  - `cache_messaging/kafka_replication.py`

### Part 4: DR Runbooks
**Status**: ✅ Completed
- 12 production DR runbooks for:
  - Region failure (6 runbooks)
  - Split-brain (3 runbooks)
  - Peak-load failover (3 runbooks)
- File:
  - `runbooks/dr_runbooks.py`

### Part 5: RTO/RPO Validation
**Status**: ✅ Completed
- RTO < 5 minutes validation framework
- RPO < 1 minute validation framework
- File:
  - `validation/rto_rpo_validation.py`

### Part 6: Compliance Mapping
**Status**: ✅ Completed
- RBI Guidelines mapping
- PCI-DSS v4.0 (all 12 requirements)
- NPCI UPI requirements
- Data localisation requirements
- File:
  - `compliance/compliance_mapping.py`

### Part 7: BCRB Presentation
**Status**: ✅ Completed
- Full stack integration test
- BCRB presentation summary
- File:
  - `dashboard/integration_tests.py`

## Usage

### Architecture Evaluation
```bash
python architecture/architecture_evaluation.py
```

### Cost Estimation
```bash
python architecture/cost_estimator.py
```

### Aurora Replication
```bash
python database/aurora_replication.py
```

### DynamoDB Replication
```bash
python database/dynamodb_replication.py
```

### Redis Replication
```bash
python cache_messaging/redis_replication.py
```

### Kafka Replication
```bash
python cache_messaging/kafka_replication.py
```

### DR Runbooks
```bash
python runbooks/dr_runbooks.py
```

### RTO/RPO Validation
```bash
python validation/rto_rpo_validation.py
```

### Compliance Mapping
```bash
python compliance/compliance_mapping.py
```

### FULL BCRB PRESENTATION & INTEGRATION TEST
```bash
python dashboard/integration_tests.py
```

## 🎨 Frontend Dashboard
A beautiful web-based dashboard is available with visualizations:

### Start the Dashboard
```bash
cd dashboard
python app.py
```

Then open your browser and go to: **http://127.0.0.1:5000**

### Dashboard Features:
- 📊 Architecture Overview (RTO/RPO targets, compliance, runbooks)
- 📈 Architecture Evaluation Chart (Active-Active vs Active-Passive)
- 💰 Cost Comparison Chart
- ⏱️ RTO/RPO Validation Chart
- ✅ Compliance Status Chart
- 📦 Architecture Components
- 🔐 Compliance Frameworks
- 📚 DR Runbooks Viewer

## Project Structure
```
d:\GNN\
├── architecture/       # Architecture design and evaluation
├── database/           # Database replication strategies
├── cache_messaging/    # Cache and messaging replication
├── runbooks/           # 12 DR runbooks
├── validation/         # RTO/RPO validation framework
├── compliance/         # Compliance mappings (RBI/PCI/NPCI/Data Loc)
├── dashboard/          # BCRB integration tests + Flask web app
│   ├── app.py         # Flask backend
│   ├── templates/
│   │   └── index.html # Frontend with charts
│   └── integration_tests.py
└── README.md
```
