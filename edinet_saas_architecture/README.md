# EDINET Multi-Tenant SaaS Architecture

## 🏗️ System Overview

This is a multi-tenant SaaS platform for EDINET financial data analysis with the following architecture:

- **PostgreSQL**: Master database with all tenant metadata and shared data
- **DuckDB**: Tenant-specific analytical database for high-performance queries
- **Docker**: Container orchestration for data synchronization
- **UUID**: Cryptographically secure identifiers for all records
- **Complete Isolation**: Physical separation between tenants

## 📁 Directory Structure

```
edinet_saas/
├── master/                      # Master system (PostgreSQL)
│   ├── database/               # PostgreSQL schemas and migrations
│   ├── api/                    # Master API server
│   ├── auth/                   # Authentication & authorization
│   └── sync/                   # Sync orchestration
│
├── tenants/                    # Tenant-specific directories
│   ├── tenant_001/            # Example tenant
│   │   ├── duckdb/           # Tenant's DuckDB files
│   │   ├── config/           # Tenant configuration
│   │   ├── cache/            # Local cache
│   │   └── logs/             # Tenant-specific logs
│   └── tenant_002/           # Another tenant
│
├── docker/                     # Docker configurations
│   ├── compose/               # Docker Compose files
│   ├── sync/                  # Sync service containers
│   └── networking/            # Network configurations
│
├── shared/                     # Shared components
│   ├── schemas/               # Data schemas
│   ├── utils/                 # Utility functions
│   └── models/                # Business logic
│
└── web/                        # Web application
    ├── frontend/              # React/Vue/Angular app
    ├── backend/               # API Gateway
    └── middleware/            # Auth & routing
```

## 🔄 Data Flow Architecture

```mermaid
graph TB
    A[Web Client] -->|HTTPS + JWT| B[API Gateway]
    B -->|Tenant Context| C[Tenant Router]
    C -->|Read Heavy| D[Tenant DuckDB]
    C -->|Write/Update| E[Master PostgreSQL]
    E -->|Sync Service| F[Docker Sync Container]
    F -->|ETL Pipeline| D
    E -->|Shared Data| G[EDINET Master Data]
    D -->|Analytics| H[Tenant Dashboard]
```

## 🚀 Quick Start

1. **Initialize Master System**
   ```bash
   cd master/
   ./init-master.sh
   ```

2. **Create New Tenant**
   ```bash
   ./scripts/create-tenant.sh --name "Company ABC" --tier "premium"
   ```

3. **Start Services**
   ```bash
   docker-compose up -d
   ```

## 📚 Documentation

- [Architecture Overview](./docs/ARCHITECTURE.md)
- [Security Model](./docs/SECURITY.md)
- [API Reference](./docs/API.md)
- [Deployment Guide](./docs/DEPLOYMENT.md)
- [Tenant Management](./docs/TENANT_MANAGEMENT.md)

## 🔒 Security Features

- UUID-based record identification
- Row-Level Security (RLS) in PostgreSQL
- Encrypted data at rest in DuckDB
- API key authentication with rate limiting
- Complete tenant isolation at filesystem level

## 📊 Performance Features

- DuckDB for sub-second analytical queries
- PostgreSQL for transactional consistency
- Redis caching layer (optional)
- Async data synchronization
- Columnar storage for financial time series

## 🛠️ Technology Stack

- **Master DB**: PostgreSQL 15+ with UUID support
- **Analytics DB**: DuckDB 0.9+
- **Containerization**: Docker & Docker Compose
- **API**: FastAPI (Python) or Express (Node.js)
- **Sync**: Apache Airflow or custom Python workers
- **Monitoring**: Prometheus + Grafana
- **Logging**: ELK Stack or Loki