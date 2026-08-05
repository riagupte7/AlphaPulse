# AlphaPulse Architectural Decision Records (ADRs)

This register records critical technical decisions made during the software engineering and infrastructure architecture design of the **AlphaPulse** platform.

---

## ADR-001: Adoption of Python 3.10+ as Core Engineering Runtime

- **Status:** Approved
- **Date:** 2026-08-04
- **Context:** The platform requires cohesive interoperability between automated DOM browser manipulation, heavy statistical NLP numerical calculation, columnar data transformations, and rapid UI interactive prototyping.
- **Decision:** Select Python 3.10+ as the singular primary application development language.
- **Consequences:**
  - *Positive:* Immediate native support for modern structural pattern matching, robust static type annotations (`PEP 604` union syntax `X | Y`), and unparalleled availability of quant/ML tooling (`scikit-learn`, `pyarrow`, `pandas`).
  - *Negative:* Global Interpreter Lock (GIL) limits multi-threaded CPU execution within single interpreter instances; mitigations achieved via process fork delegation and vectorized C-level library extensions (`numpy`, `pyarrow`).

---

## ADR-002: Columnar Apache Parquet over Relational OLTP Databases for Time-Series Storage

- **Status:** Approved
- **Date:** 2026-08-04
- **Context:** Storing millions of high-frequency sentiment observations across multiple equity instruments requires rapid aggregations over time windows without burdening analytical UI rendering.
- **Decision:** Implement abstract filesystem repositories backed by columnar Apache Parquet format (via PyArrow engine) rather than transactional RDBMS engines (PostgreSQL/MySQL).
- **Consequences:**
  - *Positive:* Orders-of-magnitude faster column projections when computing moving sentiment averages; native data compression; zero database engine operational overhead or socket connection pools required for standard deployment.
  - *Negative:* Not optimized for single-row random mutations or granular updates; accepted because social intelligence data is natively immutable and append-only.

---

## ADR-003: Selenium WebDriver Automations over Official API Subscription Ingestions

- **Status:** Approved (With Migration Path)
- **Date:** 2026-08-04
- **Context:** Official platform enterprise APIs (X/Twitter Enterprise Stream) entail prohibitive subscription cost architectures for foundational quant prototyping and independent algorithmic research applications.
- **Decision:** Utilize decoupled, resilient Selenium WebDriver automations with headless chromium deployment as the primary initial ingestion engine.
- **Consequences:**
  - *Positive:* Zero recurring data API infrastructure licensing costs during platform bootstrap and system testing phases.
  - *Negative:* High vulnerability to upstream HTML DOM schema modifications and network IP rate-limiting; mitigated by defensive multi-strategy parser heuristics and Clean Architecture interface isolation.

---

## ADR-004: Strict Clean Architecture & SOLID Layering Rules

- **Status:** Approved
- **Date:** 2026-08-04
- **Context:** Early-stage quant systems frequently degrade into unmaintainable scripts where web scrapers execute direct SQL inserts and ad-hoc string manipulations simultaneously.
- **Decision:** Enforce absolute structural segregation across domain core (`app/analysis`), application transformation (`app/processing`, `app/storage`), infrastructure (`app/scraper`), and visualization (`app/dashboard`).
- **Consequences:**
  - *Positive:* Any layer (e.g., scraper engine or storage backend) can be swapped out completely without modifying domain trading rules or signal calculation algorithms; guaranteed testability in CI/CD pipelines.
  - *Negative:* Increased initial boilerplate code and folder scaffolding density.

---

## ADR-005: Streamlit & Plotly over Custom React/Node.js Single Page Applications

- **Status:** Approved
- **Date:** 2026-08-04
- **Context:** Quantitative engineering teams require rapid dashboard iteration cycles aligned with evolving trading parameters without maintaining disparate JavaScript frontends and complex backend API synchronization architectures.
- **Decision:** Adopt Streamlit paired with Plotly interactive graph objects for frontend delivery.
- **Consequences:**
  - *Positive:* Rapid feature velocity; zero context-switching between Python backend engineering and GUI delivery; dynamic interactive time-series plots out-of-the-box.
  - *Negative:* Slightly higher UI state rendering latency compared to raw optimized React web applications; acceptable within designated 30s-60s financial intelligence polling loops.
