-- Ghana Commodity Pricing Engine Database Schema
-- This script creates the core database schema for the pricing system

-- Create database if it doesn't exist
-- Note: This may need to be run separately depending on your database system
-- CREATE DATABASE IF NOT EXISTS ghana_commodity_pricing;
-- USE ghana_commodity_pricing;

-- =====================================================
-- DIMENSION TABLES
-- =====================================================

-- Markets dimension table
CREATE TABLE IF NOT EXISTS dim_markets (
    market_id INT PRIMARY KEY,
    market_name VARCHAR(100) NOT NULL,
    location VARCHAR(100) NOT NULL,
    region VARCHAR(50) NOT NULL,
    latitude DECIMAL(10, 8) NOT NULL,
    longitude DECIMAL(11, 8) NOT NULL,
    is_active BIT DEFAULT 1,
    created_date DATETIME2 DEFAULT GETDATE(),
    updated_date DATETIME2 DEFAULT GETDATE(),
    
    -- Constraints
    CONSTRAINT chk_markets_latitude CHECK (latitude BETWEEN 4.5 AND 11.5),
    CONSTRAINT chk_markets_longitude CHECK (longitude BETWEEN -3.5 AND 1.5),
    CONSTRAINT chk_markets_region CHECK (region IN (
        'Greater Accra', 'Ashanti', 'Northern', 'Western', 'Central',
        'Upper East', 'Upper West', 'Volta', 'Eastern', 'Brong Ahafo'
    ))
);

-- Commodities dimension table
CREATE TABLE IF NOT EXISTS dim_commodities (
    commodity_id INT PRIMARY KEY,
    commodity_name VARCHAR(100) NOT NULL,
    category VARCHAR(50) NOT NULL,
    unit_of_measure VARCHAR(20) NOT NULL,
    is_active BIT DEFAULT 1,
    created_date DATETIME2 DEFAULT GETDATE(),
    updated_date DATETIME2 DEFAULT GETDATE(),
    
    -- Constraints
    CONSTRAINT chk_commodities_category CHECK (category IN (
        'Vegetables', 'Grains', 'Tubers', 'Fruits', 'Cash Crops', 
        'Oils', 'Legumes', 'Spices', 'Livestock', 'Fish'
    )),
    CONSTRAINT chk_commodities_unit CHECK (unit_of_measure IN (
        'kg', 'litre', 'bunch', 'piece', 'bag', 'tonne'
    ))
);

-- Date dimension table for time-based analysis
CREATE TABLE IF NOT EXISTS dim_date (
    date_key INT PRIMARY KEY,
    full_date DATE NOT NULL UNIQUE,
    year INT NOT NULL,
    month INT NOT NULL,
    day INT NOT NULL,
    quarter INT NOT NULL,
    month_name VARCHAR(20) NOT NULL,
    day_name VARCHAR(20) NOT NULL,
    is_weekend BIT NOT NULL,
    is_holiday BIT DEFAULT 0,
    fiscal_year INT NOT NULL,
    fiscal_quarter INT NOT NULL,
    
    -- Constraints
    CONSTRAINT chk_date_year CHECK (year BETWEEN 2020 AND 2030),
    CONSTRAINT chk_date_month CHECK (month BETWEEN 1 AND 12),
    CONSTRAINT chk_date_day CHECK (day BETWEEN 1 AND 31),
    CONSTRAINT chk_date_quarter CHECK (quarter BETWEEN 1 AND 4)
);

-- =====================================================
-- FACT TABLES
-- =====================================================

-- Price facts table - stores raw and normalized price data
CREATE TABLE IF NOT EXISTS fact_prices (
    price_id BIGINT IDENTITY(1,1) PRIMARY KEY,
    date_key INT NOT NULL,
    market_id INT NOT NULL,
    commodity_id INT NOT NULL,
    raw_price DECIMAL(10,2) NOT NULL,
    normalized_price DECIMAL(10,2) NOT NULL,
    data_source VARCHAR(50) NOT NULL,
    quality_score DECIMAL(3,2) DEFAULT 1.0,
    is_anomaly BIT DEFAULT 0,
    created_date DATETIME2 DEFAULT GETDATE(),
    updated_date DATETIME2 DEFAULT GETDATE(),
    
    -- Foreign key constraints
    CONSTRAINT fk_prices_date FOREIGN KEY (date_key) REFERENCES dim_date(date_key),
    CONSTRAINT fk_prices_market FOREIGN KEY (market_id) REFERENCES dim_markets(market_id),
    CONSTRAINT fk_prices_commodity FOREIGN KEY (commodity_id) REFERENCES dim_commodities(commodity_id),
    
    -- Data validation constraints
    CONSTRAINT chk_prices_raw_price CHECK (raw_price > 0 AND raw_price <= 10000),
    CONSTRAINT chk_prices_normalized_price CHECK (normalized_price > 0 AND normalized_price <= 10000),
    CONSTRAINT chk_prices_quality_score CHECK (quality_score BETWEEN 0.0 AND 1.0),
    CONSTRAINT chk_prices_data_source CHECK (data_source IN (
        'field_survey', 'government_api', 'market_association', 
        'mobile_app', 'third_party', 'manual_entry'
    ))
);

-- Price recommendations table - stores algorithm-generated recommendations
CREATE TABLE IF NOT EXISTS fact_price_recommendations (
    recommendation_id BIGINT IDENTITY(1,1) PRIMARY KEY,
    date_key INT NOT NULL,
    market_id INT NOT NULL,
    commodity_id INT NOT NULL,
    recommended_price DECIMAL(10,2) NOT NULL,
    confidence_score DECIMAL(3,2) NOT NULL,
    explanation TEXT,
    algorithm_version VARCHAR(20) NOT NULL,
    price_range_min DECIMAL(10,2),
    price_range_max DECIMAL(10,2),
    seasonal_adjustment DECIMAL(5,4) DEFAULT 1.0,
    created_date DATETIME2 DEFAULT GETDATE(),
    updated_date DATETIME2 DEFAULT GETDATE(),
    
    -- Foreign key constraints
    CONSTRAINT fk_recommendations_date FOREIGN KEY (date_key) REFERENCES dim_date(date_key),
    CONSTRAINT fk_recommendations_market FOREIGN KEY (market_id) REFERENCES dim_markets(market_id),
    CONSTRAINT fk_recommendations_commodity FOREIGN KEY (commodity_id) REFERENCES dim_commodities(commodity_id),
    
    -- Data validation constraints
    CONSTRAINT chk_recommendations_price CHECK (recommended_price > 0 AND recommended_price <= 10000),
    CONSTRAINT chk_recommendations_confidence CHECK (confidence_score BETWEEN 0.0 AND 1.0),
    CONSTRAINT chk_recommendations_range CHECK (
        price_range_min IS NULL OR price_range_max IS NULL OR price_range_min <= price_range_max
    ),
    CONSTRAINT chk_recommendations_seasonal CHECK (seasonal_adjustment BETWEEN 0.1 AND 10.0)
);

-- =====================================================
-- DATA QUALITY AND MONITORING TABLES
-- =====================================================

-- Data quality metrics tracking
CREATE TABLE IF NOT EXISTS data_quality_metrics (
    metric_id BIGINT IDENTITY(1,1) PRIMARY KEY,
    date_key INT NOT NULL,
    source_name VARCHAR(50) NOT NULL,
    total_records INT NOT NULL,
    valid_records INT NOT NULL,
    completeness_score DECIMAL(5,2) NOT NULL,
    accuracy_score DECIMAL(5,2) NOT NULL,
    timeliness_score DECIMAL(5,2) DEFAULT 1.0,
    consistency_score DECIMAL(5,2) DEFAULT 1.0,
    created_date DATETIME2 DEFAULT GETDATE(),
    
    -- Foreign key constraints
    CONSTRAINT fk_quality_date FOREIGN KEY (date_key) REFERENCES dim_date(date_key),
    
    -- Data validation constraints
    CONSTRAINT chk_quality_records CHECK (valid_records <= total_records),
    CONSTRAINT chk_quality_completeness CHECK (completeness_score BETWEEN 0.0 AND 1.0),
    CONSTRAINT chk_quality_accuracy CHECK (accuracy_score BETWEEN 0.0 AND 1.0),
    CONSTRAINT chk_quality_timeliness CHECK (timeliness_score BETWEEN 0.0 AND 1.0),
    CONSTRAINT chk_quality_consistency CHECK (consistency_score BETWEEN 0.0 AND 1.0)
);

-- System monitoring and alerts
CREATE TABLE IF NOT EXISTS system_alerts (
    alert_id BIGINT IDENTITY(1,1) PRIMARY KEY,
    alert_type VARCHAR(50) NOT NULL,
    severity VARCHAR(20) NOT NULL,
    message TEXT NOT NULL,
    component VARCHAR(50) NOT NULL,
    market_id INT NULL,
    commodity_id INT NULL,
    alert_date DATETIME2 DEFAULT GETDATE(),
    resolved_date DATETIME2 NULL,
    is_resolved BIT DEFAULT 0,
    created_date DATETIME2 DEFAULT GETDATE(),
    
    -- Foreign key constraints (optional references)
    CONSTRAINT fk_alerts_market FOREIGN KEY (market_id) REFERENCES dim_markets(market_id),
    CONSTRAINT fk_alerts_commodity FOREIGN KEY (commodity_id) REFERENCES dim_commodities(commodity_id),
    
    -- Data validation constraints
    CONSTRAINT chk_alerts_type CHECK (alert_type IN (
        'price_anomaly', 'data_quality', 'system_error', 'performance', 'security'
    )),
    CONSTRAINT chk_alerts_severity CHECK (severity IN ('low', 'medium', 'high', 'critical')),
    CONSTRAINT chk_alerts_component CHECK (component IN (
        'data_pipeline', 'pricing_engine', 'api_service', 'dashboard', 'database'
    ))
);

-- =====================================================
-- INDEXES FOR PERFORMANCE OPTIMIZATION
-- =====================================================

-- Indexes on fact_prices for common query patterns
CREATE INDEX IF NOT EXISTS idx_prices_date_market_commodity 
ON fact_prices (date_key, market_id, commodity_id);

CREATE INDEX IF NOT EXISTS idx_prices_market_commodity_date 
ON fact_prices (market_id, commodity_id, date_key);

CREATE INDEX IF NOT EXISTS idx_prices_anomaly_date 
ON fact_prices (is_anomaly, date_key) WHERE is_anomaly = 1;

CREATE INDEX IF NOT EXISTS idx_prices_data_source_date 
ON fact_prices (data_source, date_key);

-- Indexes on fact_price_recommendations
CREATE INDEX IF NOT EXISTS idx_recommendations_date_market_commodity 
ON fact_price_recommendations (date_key, market_id, commodity_id);

CREATE INDEX IF NOT EXISTS idx_recommendations_confidence_date 
ON fact_price_recommendations (confidence_score, date_key);

-- Indexes on dimension tables
CREATE INDEX IF NOT EXISTS idx_markets_region_active 
ON dim_markets (region, is_active);

CREATE INDEX IF NOT EXISTS idx_commodities_category_active 
ON dim_commodities (category, is_active);

-- Indexes on monitoring tables
CREATE INDEX IF NOT EXISTS idx_alerts_type_severity_date 
ON system_alerts (alert_type, severity, alert_date);

CREATE INDEX IF NOT EXISTS idx_alerts_resolved_date 
ON system_alerts (is_resolved, alert_date);

-- =====================================================
-- VIEWS FOR COMMON QUERIES
-- =====================================================

-- View for latest prices by market and commodity
CREATE VIEW IF NOT EXISTS vw_latest_prices AS
SELECT 
    p.market_id,
    m.market_name,
    m.region,
    p.commodity_id,
    c.commodity_name,
    c.category,
    c.unit_of_measure,
    p.normalized_price,
    p.quality_score,
    p.is_anomaly,
    d.full_date,
    p.created_date
FROM fact_prices p
INNER JOIN dim_markets m ON p.market_id = m.market_id
INNER JOIN dim_commodities c ON p.commodity_id = c.commodity_id
INNER JOIN dim_date d ON p.date_key = d.date_key
INNER JOIN (
    SELECT market_id, commodity_id, MAX(date_key) as max_date_key
    FROM fact_prices
    GROUP BY market_id, commodity_id
) latest ON p.market_id = latest.market_id 
    AND p.commodity_id = latest.commodity_id 
    AND p.date_key = latest.max_date_key
WHERE m.is_active = 1 AND c.is_active = 1;

-- View for price recommendations with context
CREATE VIEW IF NOT EXISTS vw_price_recommendations_with_context AS
SELECT 
    pr.recommendation_id,
    pr.market_id,
    m.market_name,
    m.region,
    pr.commodity_id,
    c.commodity_name,
    c.category,
    c.unit_of_measure,
    pr.recommended_price,
    pr.confidence_score,
    pr.explanation,
    pr.algorithm_version,
    pr.price_range_min,
    pr.price_range_max,
    d.full_date,
    pr.created_date
FROM fact_price_recommendations pr
INNER JOIN dim_markets m ON pr.market_id = m.market_id
INNER JOIN dim_commodities c ON pr.commodity_id = c.commodity_id
INNER JOIN dim_date d ON pr.date_key = d.date_key
WHERE m.is_active = 1 AND c.is_active = 1;

-- View for data quality dashboard
CREATE VIEW IF NOT EXISTS vw_data_quality_summary AS
SELECT 
    d.full_date,
    dqm.source_name,
    dqm.total_records,
    dqm.valid_records,
    dqm.completeness_score,
    dqm.accuracy_score,
    dqm.timeliness_score,
    dqm.consistency_score,
    CASE 
        WHEN dqm.completeness_score >= 0.95 AND dqm.accuracy_score >= 0.95 THEN 'Excellent'
        WHEN dqm.completeness_score >= 0.90 AND dqm.accuracy_score >= 0.90 THEN 'Good'
        WHEN dqm.completeness_score >= 0.80 AND dqm.accuracy_score >= 0.80 THEN 'Fair'
        ELSE 'Poor'
    END as quality_rating
FROM data_quality_metrics dqm
INNER JOIN dim_date d ON dqm.date_key = d.date_key;

-- =====================================================
-- STORED PROCEDURES FOR DATA OPERATIONS
-- =====================================================

-- Procedure to populate date dimension
CREATE OR ALTER PROCEDURE sp_populate_date_dimension
    @start_date DATE,
    @end_date DATE
AS
BEGIN
    SET NOCOUNT ON;
    
    DECLARE @current_date DATE = @start_date;
    
    WHILE @current_date <= @end_date
    BEGIN
        DECLARE @date_key INT = CAST(FORMAT(@current_date, 'yyyyMMdd') AS INT);
        DECLARE @year INT = YEAR(@current_date);
        DECLARE @month INT = MONTH(@current_date);
        DECLARE @day INT = DAY(@current_date);
        DECLARE @quarter INT = DATEPART(QUARTER, @current_date);
        DECLARE @month_name VARCHAR(20) = DATENAME(MONTH, @current_date);
        DECLARE @day_name VARCHAR(20) = DATENAME(WEEKDAY, @current_date);
        DECLARE @is_weekend BIT = CASE WHEN DATEPART(WEEKDAY, @current_date) IN (1, 7) THEN 1 ELSE 0 END;
        DECLARE @fiscal_year INT = CASE WHEN @month >= 7 THEN @year + 1 ELSE @year END;
        DECLARE @fiscal_quarter INT = CASE 
            WHEN @month IN (7, 8, 9) THEN 1
            WHEN @month IN (10, 11, 12) THEN 2
            WHEN @month IN (1, 2, 3) THEN 3
            ELSE 4
        END;
        
        INSERT INTO dim_date (
            date_key, full_date, year, month, day, quarter, 
            month_name, day_name, is_weekend, fiscal_year, fiscal_quarter
        )
        VALUES (
            @date_key, @current_date, @year, @month, @day, @quarter,
            @month_name, @day_name, @is_weekend, @fiscal_year, @fiscal_quarter
        );
        
        SET @current_date = DATEADD(DAY, 1, @current_date);
    END
END;

-- Procedure to calculate data quality metrics
CREATE OR ALTER PROCEDURE sp_calculate_data_quality_metrics
    @date_key INT,
    @source_name VARCHAR(50)
AS
BEGIN
    SET NOCOUNT ON;
    
    DECLARE @total_records INT;
    DECLARE @valid_records INT;
    DECLARE @completeness_score DECIMAL(5,2);
    DECLARE @accuracy_score DECIMAL(5,2);
    
    -- Calculate metrics for the specified date and source
    SELECT 
        @total_records = COUNT(*),
        @valid_records = SUM(CASE WHEN quality_score >= 0.8 THEN 1 ELSE 0 END),
        @accuracy_score = AVG(quality_score),
        @completeness_score = CAST(SUM(CASE WHEN raw_price IS NOT NULL AND normalized_price IS NOT NULL THEN 1 ELSE 0 END) AS DECIMAL(5,2)) / COUNT(*)
    FROM fact_prices
    WHERE date_key = @date_key AND data_source = @source_name;
    
    -- Insert or update quality metrics
    MERGE data_quality_metrics AS target
    USING (SELECT @date_key as date_key, @source_name as source_name) AS source
    ON target.date_key = source.date_key AND target.source_name = source.source_name
    WHEN MATCHED THEN
        UPDATE SET 
            total_records = @total_records,
            valid_records = @valid_records,
            completeness_score = @completeness_score,
            accuracy_score = @accuracy_score,
            updated_date = GETDATE()
    WHEN NOT MATCHED THEN
        INSERT (date_key, source_name, total_records, valid_records, completeness_score, accuracy_score)
        VALUES (@date_key, @source_name, @total_records, @valid_records, @completeness_score, @accuracy_score);
END;

-- =====================================================
-- INITIAL DATA SETUP
-- =====================================================

-- Populate date dimension for current year and next year
-- EXEC sp_populate_date_dimension '2024-01-01', '2025-12-31';

-- Grant permissions (adjust as needed for your environment)
-- GRANT SELECT, INSERT, UPDATE ON ALL TABLES TO pricing_engine_user;
-- GRANT EXECUTE ON ALL PROCEDURES TO pricing_engine_user;