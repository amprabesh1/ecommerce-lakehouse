# E-Commerce Lakehouse Data Platform

> **Actively under development.** This repository is a portfolio starter, not a
> deployed data platform. Starter code, illustrative SQL, and synthetic local
> data are included; cloud configuration, production ingestion, and end-to-end
> orchestration remain planned work.

## Project overview

This project lays out an extensible lakehouse for customer, product, order,
payment, and shipment data. It demonstrates an industry-standard Medallion
design using AWS S3, Databricks, Apache Spark, Delta Lake, and Airflow, with
analytics queries for commercial and fulfillment use cases.

The initial goal is to create a clear path from raw files to trusted,
analytics-ready tables without embedding account-specific infrastructure,
credentials, or unverified operational claims.

## Business problem and objectives

E-commerce data is commonly split across operational systems and arrives with
inconsistent schemas, duplicate records, changing statuses, and different
update cadences. Analysts need consistent definitions for revenue, customer
behavior, sales trends, and fulfillment.

The platform is intended to:

- Land source data without losing raw input.
- Validate, standardize, and deduplicate data before analytics use.
- Support incremental processing as sources grow.
- Publish reusable business-level datasets for SQL analysis.
- Make data quality expectations and pipeline ownership visible.

## Technology stack

| Area | Technology |
| --- | --- |
| Lakehouse compute and workspace | Databricks |
| Distributed processing | Apache Spark, PySpark |
| Storage | AWS S3 |
| Table format | Delta Lake |
| Orchestration | Apache Airflow |
| Analytics | SQL |
| Development and collaboration | Python, Git, GitHub |

S3 access is expected to use the execution environment's IAM role or instance
profile. Do not put AWS keys in code, `.env`, or committed configuration.

## System architecture

```mermaid
flowchart LR
    subgraph Sources["E-commerce source data"]
        C[Customers]
        P[Products]
        O[Orders]
        Pay[Payments]
        Ship[Shipments]
    end
    Sources --> S3In[/"AWS S3<br/>source files"/]
    S3In --> Airflow[Apache Airflow<br/>orchestration]
    Airflow --> Ingest[Databricks / PySpark<br/>ingestion and validation]
    Ingest --> Bronze[(Bronze<br/>raw Delta tables)]
    Bronze --> Silver[(Silver<br/>validated and conformed)]
    Silver --> Gold[(Gold<br/>business aggregates)]
    Gold --> SQL[SQL analytics<br/>and dashboards]
```

The diagram describes the target architecture. The checked-in DAG uses empty
placeholder tasks and does not connect to Databricks or AWS.

## Data pipeline workflow

1. **Ingest:** read source CSV files from S3 with an explicit schema and fail
   on malformed input. Preserve the source data in append-only Bronze Delta
   paths.
2. **Validate and conform:** check required columns, apply dataset-specific
   quality rules, deduplicate on business keys, standardize fields, and join
   related datasets in Silver.
3. **Process incrementally:** filter records newer than a persisted watermark.
   Watermark storage, late-arriving data handling, and idempotent writes must be
   designed before production use.
4. **Aggregate:** create Gold datasets for revenue, sales, customer behavior,
   and order fulfillment.
5. **Orchestrate:** schedule and monitor the workload with Airflow retries,
   dependencies, and operational alerting.

Only the reusable Spark starter functions, sample SQL, and a placeholder DAG
are implemented today. The sequence above is not a claim that the full pipeline
currently runs.

## Medallion architecture

- **Bronze — raw:** preserve source-shaped records in Delta for traceability
  and replay. Capture ingestion metadata as the production design evolves.
- **Silver — clean and conformed:** validate schemas, remove duplicates,
  standardize types and values, and join customers, products, orders,
  payments, and shipments.
- **Gold — business-ready:** publish documented aggregates with explicit
  business definitions, such as paid revenue by day or delivery time by
  carrier.

The Bronze writer and core Silver helpers are starter implementations. Gold
contains one example aggregation; the production table layout, transformations,
and orchestration still need to be built.

## Data quality strategy

Quality rules should run at ingestion and before promoting data between layers:

- Validate expected columns and source data types against versioned schemas.
- Reject or quarantine malformed records and retain useful error context.
- Check required values, uniqueness, accepted status values, and foreign keys.
- Reconcile row counts and monetary totals across processing stages.
- Track freshness, duplicates, null rates, and rejected records.
- Define alert thresholds and ownership before enabling scheduled production
  runs.

The repository includes required-column validation and a reusable null-check
starter, plus explicit starter schemas for the sample inputs. Confirm these
types against real source contracts before use. Dataset-specific rules,
quarantine handling, reconciliation, and monitoring are planned; no quality
results are claimed.

## Repository structure

```text
.
├── airflow/dags/                 # Placeholder orchestration DAG
├── config/                       # Example lakehouse configuration
├── data/sample/                  # Small synthetic CSV inputs
├── docs/                         # Data contracts and design notes
├── sql/analytics/                # Example business queries
├── src/ecommerce_lakehouse/
│   ├── ingestion/                # S3 CSV reader and Bronze Delta writer
│   │   └── schemas.py            # Explicit schemas for sample sources
│   ├── quality/                  # Reusable quality checks
│   └── transformations/          # Silver helpers and Gold example
├── tests/unit/                   # Standard-library unit tests
├── .env.example                  # Non-secret local configuration template
└── requirements.txt              # Runtime dependencies
```

## Setup

### Prerequisites

- Python 3.12 and Java 17 for local Spark development.
- Git.
- For cloud execution: a Databricks workspace with Spark/Delta support and
  S3 access configured through an AWS role. A local Spark install does not
  provide AWS credentials or Databricks connectivity.

### Local development

```bash
git clone <repository-url>
cd ecommerce-lakehouse
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
cp .env.example .env
python -m unittest discover -s tests/unit -v
```

The committed tests use Python's standard `unittest` library. The sample CSVs
are local fixtures; they are not automatically loaded by the S3 reader.

### Cloud configuration

1. Configure S3 access for the Databricks compute identity using your
   organization's approved IAM approach.
2. Set source and layer paths from `.env.example` in the relevant execution
   environment. The YAML file is a template and is not currently loaded by
   application code.
3. Replace the Airflow placeholder tasks with configured Databricks operators
   or jobs, and set connection, retry, alerting, and secret-management policies.
4. Validate the resulting pipeline in a non-production environment before
   scheduling it.

No cloud deployment or successful end-to-end run is asserted.

## Development roadmap

- [x] Establish repository layout, synthetic fixtures, starter documentation,
  and local unit tests.
- [x] Add starter S3 ingestion, Bronze writing, Silver validation,
  deduplication, and watermark filtering.
- [ ] Confirm starter schemas against source contracts and define a
      malformed-record policy.
- [ ] Implement complete Bronze-to-Silver transformations and incremental
  checkpoint persistence.
- [ ] Build production Gold tables and agree on business metric definitions.
- [ ] Replace the placeholder Airflow DAG tasks and add monitoring/alerting.
- [ ] Add integration tests using a local Spark session and environment-specific
  deployment guidance.

## Current project status

**Starter repository; actively under development.** The current implementation
is a set of small reusable examples and templates. AWS/Databricks credentials,
deployment configuration, production source schemas, full transformation
logic, persistent checkpoints, and live orchestration are intentionally not
included. The included source schemas describe the synthetic fixtures only.
All files under `data/sample/` are synthetic.
