# AlphaPulse System Design & Runtime Topology

This document details the systems engineering design, computational topology, thread orchestration, and operational reliability mechanisms of the **AlphaPulse** production platform.

---

## 1. System Topology Overview

AlphaPulse executes as a robust multi-process platform designed to ingest, analyze, and render high-velocity financial discussion data with predictable micro-batch execution windows.

```
┌─────────────────────────────────────────────────────────────────────────────┐
│ AlphaPulse Runtime Ecosystem                                                │
│                                                                             │
│  ┌───────────────────────┐         ┌─────────────────────────────────────┐  │
│  │ Pipeline Daemon       │         │ Interactive Web Node                │  │
│  │ [python -m app.main]  │         │ [streamlit run app/dashboard/app.py]│  │
│  │                       │         │                                     │  │
│  │ 1. Scheduled Ingestion│         │ 1. Event Loop Polling               │  │
│  │ 2. Pipeline Execution │         │ 2. Repository Read Querying         │  │
│  │ 3. Signal Inference   │         │ 3. Chart Layout Generation          │  │
│  │ 4. Atomic Write Syncs │         │ 4. Client WebSocket Broadcast       │  │
│  └───────────┬───────────┘         └──────────────────▲──────────────────┘  │
│              │                                        │                     │
│              │ [Atomic File Swap / PyArrow Parquet]   │ [Read-Only Query]   │
│              ▼                                        │                     │
│  ┌────────────────────────────────────────────────────┴──────────────────┐  │
│  │ Persistence Layer (local filesystem / NFS / Object Store)               │  │
│  │  ├── data/raw/         (JSON intermediate backups)                    │  │
│  │  ├── data/processed/   (Sanitized structural stages)                  │  │
│  │  └── data/parquet/     (Time-series optimized columnar tables)        │  │
│  └───────────────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Concurrency & Synchronization Model

To prevent read-write contention between real-time data ingestors and visualization readers, AlphaPulse utilizes **Atomic File-Replacement Pattern** over immutable time-series Parquet shards.

### Design Principles:
1. **Append-Only Sharding:** Incoming sentiment signals are batched into micro-intervals (default: 60-second partitions).
2. **Zero-Lock Read/Write:** The storage layer generates temporary staging Parquet files (`*.parquet.tmp`) during active serialization before executing atomic POSIX directory renames (`os.rename` / `shutil.move`) upon completion.
3. **Optimistic Read Access:** The Dashboard layer loads DataFrame partitions concurrently using PyArrow memory mapping without acquiring global POSIX file locks.
4. **Asynchronous Polling:** The dashboard frontend applies configurable interval triggers (`st_autorefresh` or event loops) to dynamically refresh user visual charts upon detecting new timestamps in the Parquet storage registry.

---

## 3. Resilience, Degradation & Fault Tolerance

Because social media platforms frequently update DOM hierarchies and rate-limit aggressive client IP ranges, AlphaPulse employs comprehensive failure isolation strategies.

| Failure ScENARIO | Architectural Mitigation | Recovery Strategy |
| :--- | :--- | :--- |
| **Selenium Driver Timeout / Network Drop** | Scraper routines wrap all driver interactions in explicit exponent backoff circuit breakers with automated WebDriver process termination. | Log error to diagnostic trace; backoff for 30s; respawn fresh browser instance on next scheduled cycle. |
| **DOM Schema Mutation** | `parser.py` implements multi-strategy heuristic locators (CSS classes -> XPATH attributes -> structural proximity). | If exact selectors fail, degraded fallback extractors capture unstructured payload blocks and raise alerts in monitoring telemetry. |
| **Out of Memory (OOM) on Analytics Processing** | Processing modules stream DataFrames in optimized batch sizes rather than loading entire historical corpora into in-memory pandas DataFrames. | Garbage collection triggers (`gc.collect()`) explicit memory clearing after pipeline partition persistence. |
| **Corrupted File Read in Dashboard** | Repository read protocols execute Schema Validation and verification checksums prior to analytical layout mapping. | Corrupted partitions are quarantined to `/logs/errors/`; UI renders historical data up to last valid checkpoint without crashing. |

---

## 4. Scalability Roadmap: Monolith to Distributed Infrastructure

While initial operational deployments function as unified process runtimes, the internal API architecture explicitly accommodates scale-out clustering without code rewrites:

1. **Storage Decoupling:** Replacing `ParquetHandler` local path interactions with AWS S3, Google Cloud Storage, or MinIO buckets via abstract `pyarrow.fs` filesystem backends.
2. **Worker Scaling:** Moving `app/main.py` iteration loops into standard Celery worker queues mediated by RabbitMQ or Redis message brokers.
3. **API Federation:** Replacing direct filesystem reads by the Streamlit layer with FastAPI internal querying gRPC / REST microservice boundaries.
