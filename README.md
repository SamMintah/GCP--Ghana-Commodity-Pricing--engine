# Ghana Commodity Pricing Engine

An **Azure-powered data pipeline** and **pricing recommendation engine** for Ghanaian commodity markets.  
The system ingests raw daily market prices, cleans and normalizes data, computes **recommended fair prices**, detects anomalies, and visualizes insights in **Power BI dashboards**.

This project is inspired by real-world pricing & monetization challenges, and designed to showcase skills in **data engineering, distributed pipelines, and explainable pricing logic**.

---

## 🚀 Features
- **Automated ETL**: Ingest raw commodity prices via Azure Data Factory (ADF)
- **Data Lake Storage**: Organized zones (`raw/`, `staged/`, `curated/`) in Azure Data Lake Gen2
- **Pricing Engine**: Transparent, explainable logic using Python (rolling median, seasonality, market factor)
- **Anomaly Detection**: Identify spikes and drops using MAD/Z-score
- **Analytics Warehouse**: Azure Synapse with fact/dimension schema
- **Dashboards**: Power BI reports (trends, anomalies, recommendations)
- **Infra-as-Code**: Deployable with Bicep/ARM templates
- **Optional API Layer**: Node.js/TypeScript microservice serving recommended prices

---

## 🏗️ Architecture

```mermaid
flowchart TD
    subgraph Ingestion
        A["Market Data Sources<br/>(CSV, API)"] --> B["Azure Data Factory<br/>Ingest Pipeline"]
    end

    subgraph Storage
        B --> C["Data Lake<br/>Raw Zone"]
        C --> D["ADF Data Flows<br/>Normalize & Clean"]
        D --> E["Data Lake<br/>Curated Zone"]
    end

    subgraph Compute
        E --> F["Azure Function or Synapse Notebook<br/>Python Pricing Logic"]
        F --> G["Recommended Prices<br/>(Parquet/CSV)"]
    end

    subgraph Warehouse
        G --> H["Azure Synapse Analytics<br/>Fact & Dimension Tables"]
    end

    subgraph Visualization
        H --> I["Power BI<br/>Dashboards & Reports"]
    end

    subgraph API
        H --> J["Node.js / TypeScript API<br/>/price endpoint"]
    end
```
