#!/usr/bin/env python3
"""
Database setup script for Ghana Commodity Pricing Engine.
This script creates the database schema and loads sample data.
"""

import os
import sys
import csv
import logging
from datetime import datetime
from decimal import Decimal
from pathlib import Path
from typing import List, Dict, Any

# Add src to path for imports
sys.path.append(str(Path(__file__).parent.parent.parent / 'src'))

from utils.models import Commodity, Market, PriceRecord, ValidationError
from utils.database import DatabaseManager
from utils.config import get_database_config


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class DatabaseSetup:
    """Handles database schema creation and sample data loading."""
    
    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager
        self.project_root = Path(__file__).parent.parent.parent
        
    def create_schema(self) -> bool:
        """Create database schema from SQL file."""
        try:
            schema_file = self.project_root / 'infrastructure' / 'sql' / 'schema.sql'
            
            if not schema_file.exists():
                logger.error(f"Schema file not found: {schema_file}")
                return False
            
            logger.info("Creating database schema...")
            
            with open(schema_file, 'r', encoding='utf-8') as f:
                schema_sql = f.read()
            
            # Execute schema creation (split by GO statements if using SQL Server)
            sql_statements = schema_sql.split('GO')
            
            for statement in sql_statements:
                statement = statement.strip()
                if statement:
                    self.db_manager.execute_sql(statement)
            
            logger.info("Database schema created successfully")
            return True
            
        except Exception as e:
            logger.error(f"Error creating database schema: {e}")
            return False
    
    def load_sample_data(self) -> bool:
        """Load sample data from CSV files."""
        try:
            logger.info("Loading sample data...")
            
            # Load in order due to foreign key dependencies
            success = (
                self._load_markets() and
                self._load_commodities() and
                self._load_price_data()
            )
            
            if success:
                logger.info("Sample data loaded successfully")
            else:
                logger.error("Failed to load sample data")
            
            return success
            
        except Exception as e:
            logger.error(f"Error loading sample data: {e}")
            return False
    
    def _load_markets(self) -> bool:
        """Load market data from CSV file."""
        try:
            markets_file = self.project_root / 'data' / 'sample' / 'sample_markets.csv'
            
            if not markets_file.exists():
                logger.error(f"Markets file not found: {markets_file}")
                return False
            
            logger.info("Loading markets data...")
            
            with open(markets_file, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                markets = []
                
                for row in reader:
                    try:
                        market = Market(
                            market_id=int(row['market_id']),
                            market_name=row['market_name'],
                            location=row['location'],
                            region=row['region'],
                            latitude=float(row['latitude']),
                            longitude=float(row['longitude']),
                            is_active=bool(int(row['is_active'])),
                            created_date=datetime.fromisoformat(row['created_date'])
                        )
                        markets.append(market)
                        
                    except (ValidationError, ValueError) as e:
                        logger.warning(f"Skipping invalid market record: {row} - {e}")
                        continue
            
            # Insert markets into database
            for market in markets:
                self._insert_market(market)
            
            logger.info(f"Loaded {len(markets)} markets")
            return True
            
        except Exception as e:
            logger.error(f"Error loading markets: {e}")
            return False
    
    def _load_commodities(self) -> bool:
        """Load commodity data from CSV file."""
        try:
            commodities_file = self.project_root / 'data' / 'sample' / 'sample_commodities.csv'
            
            if not commodities_file.exists():
                logger.error(f"Commodities file not found: {commodities_file}")
                return False
            
            logger.info("Loading commodities data...")
            
            with open(commodities_file, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                commodities = []
                
                for row in reader:
                    try:
                        commodity = Commodity(
                            commodity_id=int(row['commodity_id']),
                            commodity_name=row['commodity_name'],
                            category=row['category'],
                            unit_of_measure=row['unit_of_measure'],
                            is_active=bool(int(row['is_active'])),
                            created_date=datetime.fromisoformat(row['created_date'])
                        )
                        commodities.append(commodity)
                        
                    except (ValidationError, ValueError) as e:
                        logger.warning(f"Skipping invalid commodity record: {row} - {e}")
                        continue
            
            # Insert commodities into database
            for commodity in commodities:
                self._insert_commodity(commodity)
            
            logger.info(f"Loaded {len(commodities)} commodities")
            return True
            
        except Exception as e:
            logger.error(f"Error loading commodities: {e}")
            return False
    
    def _load_price_data(self) -> bool:
        """Load price data from CSV file."""
        try:
            prices_file = self.project_root / 'data' / 'sample' / 'sample_prices.csv'
            
            if not prices_file.exists():
                logger.error(f"Prices file not found: {prices_file}")
                return False
            
            logger.info("Loading price data...")
            
            with open(prices_file, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                prices = []
                
                for row in reader:
                    try:
                        price_record = PriceRecord(
                            price_id=int(row['price_id']),
                            date=datetime.fromisoformat(row['date']),
                            market_id=int(row['market_id']),
                            commodity_id=int(row['commodity_id']),
                            raw_price=Decimal(row['raw_price']),
                            normalized_price=Decimal(row['normalized_price']),
                            data_source=row['data_source'],
                            quality_score=float(row['quality_score']),
                            is_anomaly=bool(int(row['is_anomaly'])),
                            created_date=datetime.fromisoformat(row['created_date'])
                        )
                        prices.append(price_record)
                        
                    except (ValidationError, ValueError) as e:
                        logger.warning(f"Skipping invalid price record: {row} - {e}")
                        continue
            
            # Insert prices into database
            for price in prices:
                self._insert_price_record(price)
            
            logger.info(f"Loaded {len(prices)} price records")
            return True
            
        except Exception as e:
            logger.error(f"Error loading price data: {e}")
            return False
    
    def _insert_market(self, market: Market) -> bool:
        """Insert market record into database."""
        try:
            sql = """
                INSERT INTO dim_markets (
                    market_id, market_name, location, region, 
                    latitude, longitude, is_active, created_date
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """
            
            params = (
                market.market_id,
                market.market_name,
                market.location,
                market.region,
                market.latitude,
                market.longitude,
                market.is_active,
                market.created_date
            )
            
            self.db_manager.execute_sql(sql, params)
            return True
            
        except Exception as e:
            logger.error(f"Error inserting market {market.market_id}: {e}")
            return False
    
    def _insert_commodity(self, commodity: Commodity) -> bool:
        """Insert commodity record into database."""
        try:
            sql = """
                INSERT INTO dim_commodities (
                    commodity_id, commodity_name, category, 
                    unit_of_measure, is_active, created_date
                ) VALUES (?, ?, ?, ?, ?, ?)
            """
            
            params = (
                commodity.commodity_id,
                commodity.commodity_name,
                commodity.category,
                commodity.unit_of_measure,
                commodity.is_active,
                commodity.created_date
            )
            
            self.db_manager.execute_sql(sql, params)
            return True
            
        except Exception as e:
            logger.error(f"Error inserting commodity {commodity.commodity_id}: {e}")
            return False
    
    def _insert_price_record(self, price: PriceRecord) -> bool:
        """Insert price record into database."""
        try:
            # First, ensure date dimension record exists
            date_key = int(price.date.strftime('%Y%m%d'))
            self._ensure_date_record(date_key, price.date)
            
            sql = """
                INSERT INTO fact_prices (
                    date_key, market_id, commodity_id, raw_price, 
                    normalized_price, data_source, quality_score, 
                    is_anomaly, created_date
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """
            
            params = (
                date_key,
                price.market_id,
                price.commodity_id,
                price.raw_price,
                price.normalized_price,
                price.data_source,
                price.quality_score,
                price.is_anomaly,
                price.created_date
            )
            
            self.db_manager.execute_sql(sql, params)
            return True
            
        except Exception as e:
            logger.error(f"Error inserting price record {price.price_id}: {e}")
            return False
    
    def _ensure_date_record(self, date_key: int, date: datetime) -> bool:
        """Ensure date dimension record exists for the given date."""
        try:
            # Check if date record exists
            check_sql = "SELECT COUNT(*) FROM dim_date WHERE date_key = ?"
            result = self.db_manager.fetch_one(check_sql, (date_key,))
            
            if result[0] == 0:
                # Insert date record
                sql = """
                    INSERT INTO dim_date (
                        date_key, full_date, year, month, day, quarter,
                        month_name, day_name, is_weekend, fiscal_year, fiscal_quarter
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """
                
                quarter = (date.month - 1) // 3 + 1
                is_weekend = date.weekday() >= 5  # Saturday = 5, Sunday = 6
                fiscal_year = date.year + 1 if date.month >= 7 else date.year
                fiscal_quarter = ((date.month - 7) % 12) // 3 + 1
                
                params = (
                    date_key,
                    date.date(),
                    date.year,
                    date.month,
                    date.day,
                    quarter,
                    date.strftime('%B'),
                    date.strftime('%A'),
                    is_weekend,
                    fiscal_year,
                    fiscal_quarter
                )
                
                self.db_manager.execute_sql(sql, params)
            
            return True
            
        except Exception as e:
            logger.error(f"Error ensuring date record for {date}: {e}")
            return False
    
    def validate_setup(self) -> bool:
        """Validate that the database setup was successful."""
        try:
            logger.info("Validating database setup...")
            
            # Check table existence and record counts
            tables_to_check = [
                ('dim_markets', 'Markets'),
                ('dim_commodities', 'Commodities'),
                ('fact_prices', 'Price records'),
                ('dim_date', 'Date records')
            ]
            
            for table_name, description in tables_to_check:
                count_sql = f"SELECT COUNT(*) FROM {table_name}"
                result = self.db_manager.fetch_one(count_sql)
                count = result[0] if result else 0
                
                logger.info(f"{description}: {count} records")
                
                if count == 0:
                    logger.warning(f"No records found in {table_name}")
            
            # Test a sample query
            test_sql = """
                SELECT m.market_name, c.commodity_name, p.normalized_price
                FROM fact_prices p
                JOIN dim_markets m ON p.market_id = m.market_id
                JOIN dim_commodities c ON p.commodity_id = c.commodity_id
                LIMIT 5
            """
            
            results = self.db_manager.fetch_all(test_sql)
            
            if results:
                logger.info("Sample query successful - database setup validated")
                return True
            else:
                logger.error("Sample query returned no results")
                return False
                
        except Exception as e:
            logger.error(f"Error validating database setup: {e}")
            return False


def main():
    """Main function to set up the database."""
    try:
        logger.info("Starting database setup...")
        
        # Get database configuration
        db_config = get_database_config()
        
        # Initialize database manager
        db_manager = DatabaseManager(db_config)
        
        # Initialize setup handler
        setup = DatabaseSetup(db_manager)
        
        # Create schema
        if not setup.create_schema():
            logger.error("Failed to create database schema")
            return False
        
        # Load sample data
        if not setup.load_sample_data():
            logger.error("Failed to load sample data")
            return False
        
        # Validate setup
        if not setup.validate_setup():
            logger.error("Database setup validation failed")
            return False
        
        logger.info("Database setup completed successfully!")
        return True
        
    except Exception as e:
        logger.error(f"Database setup failed: {e}")
        return False
    
    finally:
        # Close database connection
        if 'db_manager' in locals():
            db_manager.close()


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)