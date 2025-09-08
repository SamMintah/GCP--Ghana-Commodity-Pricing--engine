# Build Plan: Ghana Commodity Pricing Engine (Azure)

## 0) Outcome (what you’ll demo)

* **Daily pipeline**: Ingest raw commodity prices → clean/normalize → store structured data → compute price recommendations.
* **Dashboards**: Power BI showing trends, anomalies, and “recommended price” per market.
* **Repo** with infra-as-code + docs + architecture diagram.
* **Talking points** matching Microsoft’s pricing/monetization domain.

---

## 1) Architecture (high level)

* **Storage**: Azure Data Lake (Gen2) for raw/cleaned data.
* **Ingestion/ETL**: Azure Data Factory (ADF) pipelines (copy + data flows).
* **Warehouse**: Azure Synapse Analytics (Serverless or Dedicated SQL Pool).
* **Compute (pricing)**: Azure Functions (Python) or Synapse Spark Notebook (Python).
* **Serving**: Synapse SQL views for Power BI.
* **BI**: Power BI report (published to Power BI Service).
* **CI/CD**: GitHub Actions → deploy ADF/Synapse artifacts via ARM/Bicep.

---

## 2) Milestones (weeks)

### Week 1 — Foundations & Sample Data

1. **Azure setup**

   * Create Resource Group
   * Create: Storage (Data Lake), Data Factory, Synapse Workspace, Azure SQL (optional), Key Vault.
2. **Repo & scaffolding**

   * `infra/` (Bicep/ARM), `pipelines/` (ADF JSON), `pricing/` (Python), `sql/`, `powerbi/`, `docs/`.
3. **Data model draft**

   * Commodities (maize, rice, tomatoes), markets (Makola, Kaneshie, Kumasi, Tamale), price type (retail/wholesale), units (kg, bag), source.
4. **Seed data**

   * Start with a small CSV (manually curated or from public sources). You can **simulate** a month of data to build the pipeline before real sources flow.

### Week 2 — Ingestion & Normalization

1. **Data Lake zones**

   * `raw/` → raw CSV/JSON
   * `staged/` → lightly cleaned
   * `curated/` → modeled & partitioned (parquet)
2. **ADF Pipelines**

   * `PL_ingest_daily_prices`: Copy activity from HTTP/Blob to `raw/`.
   * `DF_normalize_prices`: Mapping Data Flow (trim headers, unify units, parse dates, fix markets).
   * Schedule via **Tumbling Window** or **Daily Trigger**.
3. **Synapse integration**

   * Create external tables over `curated/` (parquet) *or* copy into warehouse tables.

### Week 3 — Pricing Logic & Anomaly Detection

1. **Core pricing**

   * Start simple (transparent & explainable):

     * **7-day rolling median** as baseline.
     * **Seasonality factor** (month-of-year adjustment).
     * **Market factor** (market-specific bias).
     * Output: `recommended_price`, `lower_bound`, `upper_bound`, `rationale`.
2. **Anomaly flags**

   * Z-score or Median Absolute Deviation (MAD) per market/commodity/day.
   * Tag records as `spike`, `drop`, `outlier=false/true`.
3. **Implementation**

   * Azure Function (Python) or Synapse Spark Notebook:

     * Read `curated` parquet → compute → write `curated/pricing/`.
   * Create **Synapse SQL view** joining raw + pricing outputs.

### Week 4 — Power BI & First Demo

1. **Model & visuals**

   * **Pages**:

     * Overview: KPI cards (avg price, delta week/week, #anomalies).
     * Commodity Detail: trend line, recommended vs actual, forecast band.
     * Market Map/Table: markets ranked by volatility.
     * Data Quality: missing values, late files, source coverage.
2. **Publish** to Power BI Service; refresh from Synapse SQL view.
3. **Docs**

   * README with **diagram**, pipeline screenshots, and “How to run.”

### Week 5 — Productionize & Optimize

1. **Data quality checks**

   * Great Expectations or lightweight SQL checks (nulls, duplicates, unit validity).
   * ADF failure notifications (email/webhook).
2. **Performance**

   * Partition curated parquet by `commodity/date`.
   * Batch ingestion (coalesce small files).
   * Cache lookups (market dictionary).
3. **Infra-as-code**

   * Bicep/ARM templates for Storage, ADF, Synapse artifacts.
   * GitHub Actions workflow to deploy ADF pipelines from JSON.

### Week 6 — Stretch Goals (optional, high impact)

* **Forecasting (transparent)**: Prophet or statsmodels seasonal decomposition (document assumptions).
* **What-if**: UI slider (Power BI parameter) for subsidy/tax scenario to see price recommendation shifts.
* **API**: Lightweight Node.js endpoint to serve `recommended_price` by (commodity, market, date), with rate limiting and API key.
* **Cost dashboard**: Track Azure costs per service (FinOps angle).

---

## 3) Data model (practical schema)

**Synapse table (star-ish schema)**

```sql
-- Dimensions
CREATE TABLE dim_market (
  market_id INT IDENTITY PRIMARY KEY,
  market_name VARCHAR(100),
  region VARCHAR(100),
  latitude FLOAT,
  longitude FLOAT,
  is_active BIT DEFAULT 1
);

CREATE TABLE dim_commodity (
  commodity_id INT IDENTITY PRIMARY KEY,
  commodity_name VARCHAR(100),       -- "maize", "rice", "tomato"
  unit VARCHAR(20)                   -- "kg", "bag", "crate"
);

-- Facts (actuals)
CREATE TABLE fact_prices (
  price_id BIGINT IDENTITY PRIMARY KEY,
  commodity_id INT REFERENCES dim_commodity(commodity_id),
  market_id INT REFERENCES dim_market(market_id),
  price DECIMAL(12,2),
  currency CHAR(3) DEFAULT 'GHS',
  unit VARCHAR(20),
  observed_date DATE,
  source VARCHAR(200),
  ingested_at DATETIME2 DEFAULT SYSDATETIME()
);

-- Facts (recommendations)
CREATE TABLE fact_price_recommendations (
  rec_id BIGINT IDENTITY PRIMARY KEY,
  commodity_id INT REFERENCES dim_commodity(commodity_id),
  market_id INT REFERENCES dim_market(market_id),
  observed_date DATE,
  recommended_price DECIMAL(12,2),
  lower_bound DECIMAL(12,2),
  upper_bound DECIMAL(12,2),
  baseline_method VARCHAR(50),        -- "rolling_median_7d"
  seasonality_factor DECIMAL(6,3),
  market_factor DECIMAL(6,3),
  anomaly_flag BIT,
  rationale NVARCHAR(400),
  computed_at DATETIME2 DEFAULT SYSDATETIME()
);
```

**Partitioning**: In Data Lake, store `curated/fact_prices/commodity_name=maize/observed_date=2025-08-01/*.parquet`.

---

## 4) Pricing logic (transparent & explainable)

**Baseline (per commodity+market):**

* `baseline = rolling_median(price, window=7 days)`
  **Seasonality factor**:
* `seasonality = median(price for same month over last N years) / overall median`
  **Market factor** (optional first pass):
* `market_factor = median(price in market last 30d) / median(price across all markets last 30d)`
  **Recommended:**
* `rec = baseline * seasonality * market_factor`
* Bounds: `± (1.5 * MAD)` around baseline to form a band.

**Anomaly detection:**

* Mark `anomaly = abs(price - baseline) > k * MAD` (k ≈ 3).

> Keep it simple, deterministic, and well-commented. That’s a strength in pricing systems.

---

## 5) ADF pipelines (names & steps)

**`PL_ingest_daily_prices`**

* Trigger: 08:00 GMT daily.
* Copy: HTTP/Blob → Data Lake `raw/YYYY/MM/DD/`.
* Log run metadata (rows, bytes, latency) to a table `etl_runs`.

**`DF_normalize_prices` (Mapping Data Flow)**

* Read `raw` → cast types, trim/standardize market & commodity names, convert units → write `staged/`.
* Join with reference tables (`dim_market`, `dim_commodity`) for IDs.
* Output parquet to `curated/fact_prices/…`.

**`PL_compute_recommendations`**

* Custom activity (Azure Function) OR Synapse Notebook activity:

  * Read `curated/fact_prices` parquet.
  * Compute recs & anomalies.
  * Write `curated/fact_price_recommendations` parquet + load to Synapse table.

**`PL_refresh_powerbi`** (optional)

* After compute, call Power BI REST API to refresh dataset.

---

## 6) Synapse views for BI

```sql
CREATE VIEW vw_price_trends AS
SELECT
  dcom.commodity_name,
  dm.market_name,
  f.observed_date,
  f.price,
  r.recommended_price,
  r.lower_bound,
  r.upper_bound,
  r.anomaly_flag
FROM fact_prices f
JOIN dim_commodity dcom ON f.commodity_id = dcom.commodity_id
JOIN dim_market dm ON f.market_id = dm.market_id
LEFT JOIN fact_price_recommendations r
  ON r.commodity_id = f.commodity_id
 AND r.market_id = f.market_id
 AND r.observed_date = f.observed_date;
```

---

## 7) Power BI report (minimum viable)

**Pages & visuals**

* **Overview**: KPI cards (Avg Price today, % change WoW, # anomalies today), line chart (last 30 days).
* **By Commodity**: Slicer (commodity), line chart (actual vs recommended), band (bounds), table (top 10 anomaly markets).
* **By Market**: Slicer (market), trend + distribution histogram.
* **Data Quality**: stacked bar (# nulls, late files), table of last runs with durations.

---

## 8) Repo structure

```
ghana-pricing-engine/
  infra/
    main.bicep
  pipelines/
    adf/
      PL_ingest_daily_prices.json
      DF_normalize_prices.json
      PL_compute_recommendations.json
  pricing/
    compute_recommendations.py
    requirements.txt
  sql/
    01_dims.sql
    02_facts.sql
    03_views.sql
  powerbi/
    GhanaPricing.pbix
  docs/
    architecture.md
    runbook.md
    data_dictionary.md
  README.md
```

---

## 9) Success criteria 

* **Reliability**: Daily pipeline completes < 10 min, success rate > 95% (last 14 days).
* **Quality**: < 1% nulls post-normalization; unit consistency 100%; market/commodity taxonomy enforced.
* **Explainability**: Each recommendation shows inputs and factors (baseline, seasonal, market).
* **Observability**: ADF run metrics + cost awareness (simple table/Power BI page).
* **Security**: Keys in Key Vault; no secrets in code.

---
