# AlphaPulse Architecture Strategy

This document articulates the architectural principles, organizational layers, and structural design pattern governing the **AlphaPulse Real-Time Indian Stock Market Intelligence Platform**.

---

## 1. Architectural Philosophy & Objectives

AlphaPulse operates in a low-latency, highly asynchronous financial intelligence context. To support rapid iterative feature growth while preventing systemic technical debt, the repository strictly adheres to **Clean Architecture** (Uncle Bob's Architecture) and **SOLID Object-Oriented Engineering Design**.

### Core Quality Attributes:
1. **Maintainability:** Clear structural boundaries prevent unintended coupling between data extraction mechanics, quantitative modeling, and graphical user interfaces.
2. **Testability:** Every domain component can be tested in isolation via interfaces and Dependency Injection (DI) without requiring active web network connections or actual hardware display drivers.
3. **Scalability:** Computational operations (processing and sentiment evaluation) can be seamlessly detached from storage and presentation strata to run on distributed worker nodes.
4. **Resilience:** Upstream scraper failures or structural DOM mutations on targeted web streams do not corrupt existing analytical data or degrade existing dashboard presentations.

---

## 2. Layered Clean Architecture Breakdown

The application structure is segregated into distinct unidirectional concentric rings of responsibility, ensuring that internal business policies have zero awareness of external transport or UI implementations.

```
       ┌────────────────────────────────────────────────────────┐
       │ Presentation & Infrastructure Layer                    │
       │  (app.dashboard, app.scraper.browser, external APIs)   │
       └───────────────────────────┬────────────────────────────┘
                                   │  [Depends On]
                                   ▼
       ┌────────────────────────────────────────────────────────┐
       │ Application Services & Data Adapters Layer             │
       │  (app.processing, app.storage, pipeline orchestration) │
       └───────────────────────────┬────────────────────────────┘
                                   │  [Depends On]
                                   ▼
       ┌────────────────────────────────────────────────────────┐
       │ Domain & Quant Intelligence Core Layer                 │
       │  (app.analysis, domain signals, analytical interfaces) │
       └────────────────────────────────────────────────────────┘
```

### Layer Details:

#### 1. Domain & Quant Intelligence Core (`app.analysis`)
- **Responsibility:** Contains critical trading logic, sentiment lexicons, confidence evaluation algorithms, and signal decision mechanics.
- **Dependencies:** Pure Python and mathematics/statistical libraries (`numpy`, `pandas`, `scikit-learn`). It has zero dependencies on scrapers, file IO systems, or visualization tools.
- **Key Modules:** `signal_generator.py`, `sentiment.py`, `confidence.py`, `finance_dictionary.py`.

#### 2. Application Services & Transformation (`app.processing`, `app.storage`)
- **Responsibility:** Transforms raw web artifacts into standardized structured entities, deduplicates incoming vectors, computes analytical features, and delegates persistence to repository abstractions.
- **Dependencies:** Relies on interface contracts for storage. Employs Parquet optimization via `pyarrow`.
- **Key Modules:** `cleaner.py`, `deduplicator.py`, `repository.py`, `parquet_handler.py`.

#### 3. Infrastructure & Ingestion (`app.scraper`, `app.utils`)
- **Responsibility:** Interacts with external hardware, browser engines (`selenium`), logging infrastructure, file environment configurations, and network endpoints.
- **Dependencies:** Third-party drivers (`webdriver-manager`, `lxml`, `beautifulsoup4`).
- **Key Modules:** `browser.py`, `scraper.py`, `parser.py`, `config.py`.

#### 4. Presentation & Visualization (`app.dashboard`)
- **Responsibility:** Consumes analytical data repositories to project real-time charts, actionable indicators, and interactive user interfaces.
- **Dependencies:** UI Frameworks (`streamlit`, `plotly`).
- **Key Modules:** `app.py`, `charts.py`, `components.py`.

---

## 3. SOLID Enforcement Rules

1. **Single Responsibility Principle (SRP):** Each class and module possesses a singular reason for change. For instance, `parser.py` exists solely to convert HTML DOM strings into structured Python dicts; it performs zero sentiment analysis or database writing.
2. **Open-Closed Principle (OCP):** Analytical scoring algorithms are open for extension via polymorphically defined base classes (e.g., subclassing an abstract `BaseSentimentScorer`), but closed for direct destructive modification.
3. **Liskov Substitution Principle (LSP):** Custom data repositories must seamlessly substitute the abstract `AbstractRepository` base class without altering application behavioral contracts.
4. **Interface Segregation Principle (ISP):** Interfaces are narrowly focused. Scraper consumers depend only on data scraping methods without inheriting unneeded charting or database maintenance functions.
5. **Dependency Inversion Principle (DIP):** High-level orchestration scripts (`app/main.py`) rely entirely on abstract service interfaces rather than instantiated low-level classes.

---

## 4. Module Interaction Flow

```mermaid
graph TD
    A[app/main.py Orchestrator] -->|1. Triggers Scraping| B(app.scraper.scraper)
    B -->|Uses| C[app.scraper.browser]
    B -->|Outputs Raw Docs| D(app.processing.cleaner)
    D -->|Sanitizes & Normalizes| E[app.processing.deduplicator]
    E -->|Feeds Features| F(app.analysis.sentiment)
    F -->|Scores & Ranks| G[app.analysis.signal_generator]
    G -->|Outputs Signal Objects| H(app.storage.repository)
    H -->|Persists Columnar Files| I[(Data / Parquet Layer)]
    J[app.dashboard.app] -->|Reads via Interface| H
    J -->|Renders Real-Time Analytics| K[Streamlit / Plotly UI]
```
