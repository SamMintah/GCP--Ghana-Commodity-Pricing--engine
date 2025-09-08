ghana-commodity-pricing-engine/
│
├── 📁 data/
│   ├── raw/                          # Raw data files (CSV uploads)
│   │   ├── markets.csv
│   │   ├── commodities.csv
│   │   ├── daily_prices_2025_09.csv
│   │   └── weather_data.csv
│   ├── processed/                    # Cleaned and transformed data
│   │   ├── normalized_prices.csv
│   │   └── price_trends.csv
│   └── sample/                       # Sample data for development
│       ├── sample_markets.csv
│       ├── sample_commodities.csv
│       └── sample_prices.csv
│
├── 📁 src/
│   ├── 📁 data_pipeline/
│   │   ├── __init__.py
│   │   ├── ingestion.py             # Data ingestion logic
│   │   ├── validation.py            # Data quality validation
│   │   ├── transformation.py        # ETL transformations
│   │   └── loader.py               # Data loading utilities
│   │
│   ├── 📁 pricing_engine/
│   │   ├── __init__.py
│   │   ├── statistical_pricing.py   # Core pricing algorithms
│   │   ├── anomaly_detection.py     # Outlier detection
│   │   ├── seasonal_adjustment.py   # Seasonality handling
│   │   └── confidence_scoring.py    # Confidence calculations
│   │
│   ├── 📁 ai_services/
│   │   ├── __init__.py
│   │   ├── price_explainer.py       # AI price explanations
│   │   ├── market_predictor.py      # ML price predictions
│   │   ├── insights_generator.py    # Market intelligence
│   │   └── chatbot_handler.py       # Farmer chatbot
│   │
│   ├── 📁 api/
│   │   ├── package.json
│   │   ├── server.js                # Express.js API server
│   │   ├── 📁 routes/
│   │   │   ├── prices.js            # Price recommendation endpoints
│   │   │   ├── insights.js          # Market insights endpoints
│   │   │   └── predictions.js       # Price prediction endpoints
│   │   ├── 📁 middleware/
│   │   │   ├── auth.js              # Authentication middleware
│   │   │   └── validation.js        # Request validation
│   │   └── 📁 utils/
│   │       ├── database.js          # Database connection
│   │       └── logger.js            # Logging utilities
│   │
│   └── 📁 utils/
│       ├── __init__.py
│       ├── config.py               # Configuration management
│       ├── database.py             # Database utilities
│       ├── azure_client.py         # Azure service clients
│       └── helpers.py              # Common utility functions
│
├── 📁 infrastructure/
│   ├── 📁 azure/
│   │   ├── main.bicep              # Main Azure infrastructure
│   │   ├── data-factory.bicep      # Data Factory resources
│   │   ├── storage.bicep           # Storage account setup
│   │   ├── synapse.bicep           # Synapse workspace
│   │   └── parameters.json         # Deployment parameters
│   │
│   ├── 📁 sql/
│   │   ├── schema.sql              # Database schema creation
│   │   ├── views.sql               # Analytics views
│   │   ├── functions.sql           # Custom SQL functions
│   │   └── sample_data.sql         # Sample data inserts
│   │
│   └── 📁 adf_pipelines/
│       ├── daily_price_ingestion.json
│       ├── data_quality_check.json
│       └── price_calculation.json
│
├── 📁 dashboards/
│   ├── 📁 powerbi/
│   │   ├── Ghana_Agricultural_Insights.pbix
│   │   ├── farmer_dashboard.pbix
│   │   └── trader_dashboard.pbix
│   │
│   └── 📁 web_dashboard/           # Optional: Web-based dashboard
│       ├── index.html
│       ├── styles.css
│       └── dashboard.js
│
├── 📁 scripts/
│   ├── setup/
│   │   ├── setup_azure_services.py    # Azure service setup automation
│   │   ├── create_sample_data.py      # Generate sample data
│   │   └── deploy_infrastructure.sh   # Infrastructure deployment
│   │
│   ├── data_processing/
│   │   ├── daily_price_update.py      # Daily data processing
│   │   ├── backfill_historical.py    # Historical data processing
│   │   └── data_quality_report.py    # Data quality monitoring
│   │
│   └── maintenance/
│       ├── backup_data.py             # Data backup utilities
│       ├── clean_old_data.py          # Data retention management
│       └── health_check.py            # System health monitoring
│
├── 📁 tests/
│   ├── unit/
│   │   ├── test_pricing_engine.py     # Unit tests for pricing algorithms
│   │   ├── test_data_pipeline.py      # Unit tests for data processing
│   │   └── test_api_endpoints.py      # Unit tests for API
│   │
│   ├── integration/
│   │   ├── test_end_to_end.py         # Full pipeline tests
│   │   └── test_azure_services.py     # Azure integration tests
│   │
│   └── fixtures/
│       ├── sample_data.json           # Test data fixtures
│       └── mock_responses.json        # Mock API responses
│
├── 📁 docs/
│   ├── README.md                      # Project overview
│   ├── ARCHITECTURE.md                # System architecture
│   ├── API_DOCUMENTATION.md           # API documentation
│   ├── DEPLOYMENT_GUIDE.md            # Deployment instructions
│   ├── USER_GUIDE.md                  # End-user documentation
│   ├── AI_FEATURES.md                 # AI capabilities guide
│   ├── DATA_DICTIONARY.md             # Data schema documentation
│   └── 📁 images/
│       ├── architecture_diagram.png
│       ├── dashboard_screenshots/
│       └── flow_diagrams/
│
├── 📁 config/
│   ├── development.yaml               # Development environment config
│   ├── production.yaml                # Production environment config
│   ├── azure_config.json              # Azure service configurations
│   └── .env.example                   # Environment variables template
│
├── 📁 notebooks/                      # Jupyter notebooks for analysis
│   ├── data_exploration.ipynb         # Initial data analysis
│   ├── pricing_algorithm_testing.ipynb
│   ├── ai_model_training.ipynb        # ML model development
│   └── market_analysis.ipynb          # Business insights
│
├── 📁 logs/                          # Application logs
│   ├── data_pipeline/
│   ├── api/
│   └── ai_services/
│
├── 📁 .github/                       # GitHub workflows
│   └── workflows/
│       ├── ci.yml                     # Continuous Integration
│       ├── deploy.yml                 # Deployment pipeline
│       └── data_quality.yml           # Automated data quality checks
│
├── 📋 Root Files
├── .gitignore                         # Git ignore rules
├── requirements.txt                   # Python dependencies
├── environment.yml                    # Conda environment
├── docker-compose.yml                 # Local development setup
├── Dockerfile                         # Container configuration
├── LICENSE                           # Project license
├── CHANGELOG.md                      # Version history
└── CONTRIBUTING.md                   # Contribution guidelines