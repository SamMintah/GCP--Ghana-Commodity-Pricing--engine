"""
Data models for the Ghana Commodity Pricing Engine.
Implements validation and data structures for core entities.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, List, Dict, Any
from decimal import Decimal
import re


class ValidationError(Exception):
    """Custom exception for data validation errors."""
    pass


@dataclass
class Commodity:
    """Data model for commodity information with validation."""
    
    commodity_id: int
    commodity_name: str
    category: str
    unit_of_measure: str
    is_active: bool = True
    created_date: Optional[datetime] = field(default_factory=datetime.now)
    
    def __post_init__(self):
        """Validate commodity data after initialization."""
        self._validate_commodity_id()
        self._validate_commodity_name()
        self._validate_category()
        self._validate_unit_of_measure()
    
    def _validate_commodity_id(self):
        """Validate commodity ID is positive integer."""
        if not isinstance(self.commodity_id, int) or self.commodity_id <= 0:
            raise ValidationError(f"Commodity ID must be a positive integer, got: {self.commodity_id}")
    
    def _validate_commodity_name(self):
        """Validate commodity name is non-empty string."""
        if not isinstance(self.commodity_name, str) or not self.commodity_name.strip():
            raise ValidationError(f"Commodity name must be a non-empty string, got: {self.commodity_name}")
        
        if len(self.commodity_name) > 100:
            raise ValidationError(f"Commodity name must be 100 characters or less, got: {len(self.commodity_name)}")
    
    def _validate_category(self):
        """Validate commodity category."""
        valid_categories = {
            'Vegetables', 'Grains', 'Tubers', 'Fruits', 'Cash Crops', 
            'Oils', 'Legumes', 'Spices', 'Livestock', 'Fish'
        }
        
        if not isinstance(self.category, str) or self.category not in valid_categories:
            raise ValidationError(f"Category must be one of {valid_categories}, got: {self.category}")
    
    def _validate_unit_of_measure(self):
        """Validate unit of measure."""
        valid_units = {'kg', 'litre', 'bunch', 'piece', 'bag', 'tonne'}
        
        if not isinstance(self.unit_of_measure, str) or self.unit_of_measure not in valid_units:
            raise ValidationError(f"Unit of measure must be one of {valid_units}, got: {self.unit_of_measure}")
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert commodity to dictionary representation."""
        return {
            'commodity_id': self.commodity_id,
            'commodity_name': self.commodity_name,
            'category': self.category,
            'unit_of_measure': self.unit_of_measure,
            'is_active': self.is_active,
            'created_date': self.created_date.isoformat() if self.created_date else None
        }


@dataclass
class Market:
    """Data model for market information with validation."""
    
    market_id: int
    market_name: str
    location: str
    region: str
    latitude: float
    longitude: float
    is_active: bool = True
    created_date: Optional[datetime] = field(default_factory=datetime.now)
    
    def __post_init__(self):
        """Validate market data after initialization."""
        self._validate_market_id()
        self._validate_market_name()
        self._validate_location()
        self._validate_region()
        self._validate_coordinates()
    
    def _validate_market_id(self):
        """Validate market ID is positive integer."""
        if not isinstance(self.market_id, int) or self.market_id <= 0:
            raise ValidationError(f"Market ID must be a positive integer, got: {self.market_id}")
    
    def _validate_market_name(self):
        """Validate market name is non-empty string."""
        if not isinstance(self.market_name, str) or not self.market_name.strip():
            raise ValidationError(f"Market name must be a non-empty string, got: {self.market_name}")
        
        if len(self.market_name) > 100:
            raise ValidationError(f"Market name must be 100 characters or less, got: {len(self.market_name)}")
    
    def _validate_location(self):
        """Validate location is non-empty string."""
        if not isinstance(self.location, str) or not self.location.strip():
            raise ValidationError(f"Location must be a non-empty string, got: {self.location}")
        
        if len(self.location) > 100:
            raise ValidationError(f"Location must be 100 characters or less, got: {len(self.location)}")
    
    def _validate_region(self):
        """Validate region is a valid Ghana region."""
        valid_regions = {
            'Greater Accra', 'Ashanti', 'Northern', 'Western', 'Central',
            'Upper East', 'Upper West', 'Volta', 'Eastern', 'Brong Ahafo'
        }
        
        if not isinstance(self.region, str) or self.region not in valid_regions:
            raise ValidationError(f"Region must be one of {valid_regions}, got: {self.region}")
    
    def _validate_coordinates(self):
        """Validate latitude and longitude are within Ghana's bounds."""
        # Ghana's approximate bounds
        if not isinstance(self.latitude, (int, float)) or not (4.5 <= self.latitude <= 11.5):
            raise ValidationError(f"Latitude must be between 4.5 and 11.5 for Ghana, got: {self.latitude}")
        
        if not isinstance(self.longitude, (int, float)) or not (-3.5 <= self.longitude <= 1.5):
            raise ValidationError(f"Longitude must be between -3.5 and 1.5 for Ghana, got: {self.longitude}")
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert market to dictionary representation."""
        return {
            'market_id': self.market_id,
            'market_name': self.market_name,
            'location': self.location,
            'region': self.region,
            'latitude': self.latitude,
            'longitude': self.longitude,
            'is_active': self.is_active,
            'created_date': self.created_date.isoformat() if self.created_date else None
        }


@dataclass
class PriceRecord:
    """Data model for price records with validation."""
    
    price_id: int
    date: datetime
    market_id: int
    commodity_id: int
    raw_price: Decimal
    normalized_price: Decimal
    data_source: str
    quality_score: float = 1.0
    is_anomaly: bool = False
    created_date: Optional[datetime] = field(default_factory=datetime.now)
    
    def __post_init__(self):
        """Validate price record data after initialization."""
        self._validate_price_id()
        self._validate_date()
        self._validate_market_id()
        self._validate_commodity_id()
        self._validate_prices()
        self._validate_data_source()
        self._validate_quality_score()
    
    def _validate_price_id(self):
        """Validate price ID is positive integer."""
        if not isinstance(self.price_id, int) or self.price_id <= 0:
            raise ValidationError(f"Price ID must be a positive integer, got: {self.price_id}")
    
    def _validate_date(self):
        """Validate date is a datetime object and not in the future."""
        if not isinstance(self.date, datetime):
            raise ValidationError(f"Date must be a datetime object, got: {type(self.date)}")
        
        if self.date > datetime.now():
            raise ValidationError(f"Date cannot be in the future, got: {self.date}")
    
    def _validate_market_id(self):
        """Validate market ID is positive integer."""
        if not isinstance(self.market_id, int) or self.market_id <= 0:
            raise ValidationError(f"Market ID must be a positive integer, got: {self.market_id}")
    
    def _validate_commodity_id(self):
        """Validate commodity ID is positive integer."""
        if not isinstance(self.commodity_id, int) or self.commodity_id <= 0:
            raise ValidationError(f"Commodity ID must be a positive integer, got: {self.commodity_id}")
    
    def _validate_prices(self):
        """Validate price values are positive decimals."""
        if not isinstance(self.raw_price, (Decimal, int, float)) or float(self.raw_price) <= 0:
            raise ValidationError(f"Raw price must be a positive number, got: {self.raw_price}")
        
        if not isinstance(self.normalized_price, (Decimal, int, float)) or float(self.normalized_price) <= 0:
            raise ValidationError(f"Normalized price must be a positive number, got: {self.normalized_price}")
        
        # Convert to Decimal if not already
        if not isinstance(self.raw_price, Decimal):
            self.raw_price = Decimal(str(self.raw_price))
        
        if not isinstance(self.normalized_price, Decimal):
            self.normalized_price = Decimal(str(self.normalized_price))
        
        # Check for reasonable price ranges (0.01 to 10000 GHS)
        if not (Decimal('0.01') <= self.raw_price <= Decimal('10000')):
            raise ValidationError(f"Raw price must be between 0.01 and 10000, got: {self.raw_price}")
        
        if not (Decimal('0.01') <= self.normalized_price <= Decimal('10000')):
            raise ValidationError(f"Normalized price must be between 0.01 and 10000, got: {self.normalized_price}")
    
    def _validate_data_source(self):
        """Validate data source is from approved sources."""
        valid_sources = {
            'field_survey', 'government_api', 'market_association', 
            'mobile_app', 'third_party', 'manual_entry'
        }
        
        if not isinstance(self.data_source, str) or self.data_source not in valid_sources:
            raise ValidationError(f"Data source must be one of {valid_sources}, got: {self.data_source}")
    
    def _validate_quality_score(self):
        """Validate quality score is between 0.0 and 1.0."""
        if not isinstance(self.quality_score, (int, float)) or not (0.0 <= self.quality_score <= 1.0):
            raise ValidationError(f"Quality score must be between 0.0 and 1.0, got: {self.quality_score}")
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert price record to dictionary representation."""
        return {
            'price_id': self.price_id,
            'date': self.date.isoformat(),
            'market_id': self.market_id,
            'commodity_id': self.commodity_id,
            'raw_price': float(self.raw_price),
            'normalized_price': float(self.normalized_price),
            'data_source': self.data_source,
            'quality_score': self.quality_score,
            'is_anomaly': self.is_anomaly,
            'created_date': self.created_date.isoformat() if self.created_date else None
        }


@dataclass
class PriceRecommendation:
    """Data model for price recommendations with validation."""
    
    recommendation_id: int
    date: datetime
    market_id: int
    commodity_id: int
    recommended_price: Decimal
    confidence_score: float
    explanation: str
    algorithm_version: str
    created_date: Optional[datetime] = field(default_factory=datetime.now)
    
    def __post_init__(self):
        """Validate price recommendation data after initialization."""
        self._validate_recommendation_id()
        self._validate_date()
        self._validate_market_id()
        self._validate_commodity_id()
        self._validate_recommended_price()
        self._validate_confidence_score()
        self._validate_explanation()
        self._validate_algorithm_version()
    
    def _validate_recommendation_id(self):
        """Validate recommendation ID is positive integer."""
        if not isinstance(self.recommendation_id, int) or self.recommendation_id <= 0:
            raise ValidationError(f"Recommendation ID must be a positive integer, got: {self.recommendation_id}")
    
    def _validate_date(self):
        """Validate date is a datetime object."""
        if not isinstance(self.date, datetime):
            raise ValidationError(f"Date must be a datetime object, got: {type(self.date)}")
    
    def _validate_market_id(self):
        """Validate market ID is positive integer."""
        if not isinstance(self.market_id, int) or self.market_id <= 0:
            raise ValidationError(f"Market ID must be a positive integer, got: {self.market_id}")
    
    def _validate_commodity_id(self):
        """Validate commodity ID is positive integer."""
        if not isinstance(self.commodity_id, int) or self.commodity_id <= 0:
            raise ValidationError(f"Commodity ID must be a positive integer, got: {self.commodity_id}")
    
    def _validate_recommended_price(self):
        """Validate recommended price is positive decimal."""
        if not isinstance(self.recommended_price, (Decimal, int, float)) or float(self.recommended_price) <= 0:
            raise ValidationError(f"Recommended price must be a positive number, got: {self.recommended_price}")
        
        # Convert to Decimal if not already
        if not isinstance(self.recommended_price, Decimal):
            self.recommended_price = Decimal(str(self.recommended_price))
        
        # Check for reasonable price ranges (0.01 to 10000 GHS)
        if not (Decimal('0.01') <= self.recommended_price <= Decimal('10000')):
            raise ValidationError(f"Recommended price must be between 0.01 and 10000, got: {self.recommended_price}")
    
    def _validate_confidence_score(self):
        """Validate confidence score is between 0.0 and 1.0."""
        if not isinstance(self.confidence_score, (int, float)) or not (0.0 <= self.confidence_score <= 1.0):
            raise ValidationError(f"Confidence score must be between 0.0 and 1.0, got: {self.confidence_score}")
    
    def _validate_explanation(self):
        """Validate explanation is non-empty string."""
        if not isinstance(self.explanation, str) or not self.explanation.strip():
            raise ValidationError(f"Explanation must be a non-empty string, got: {self.explanation}")
        
        if len(self.explanation) > 1000:
            raise ValidationError(f"Explanation must be 1000 characters or less, got: {len(self.explanation)}")
    
    def _validate_algorithm_version(self):
        """Validate algorithm version follows semantic versioning."""
        if not isinstance(self.algorithm_version, str):
            raise ValidationError(f"Algorithm version must be a string, got: {type(self.algorithm_version)}")
        
        # Basic semantic versioning pattern (e.g., "1.0.0", "2.1.3")
        version_pattern = r'^\d+\.\d+\.\d+$'
        if not re.match(version_pattern, self.algorithm_version):
            raise ValidationError(f"Algorithm version must follow semantic versioning (x.y.z), got: {self.algorithm_version}")
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert price recommendation to dictionary representation."""
        return {
            'recommendation_id': self.recommendation_id,
            'date': self.date.isoformat(),
            'market_id': self.market_id,
            'commodity_id': self.commodity_id,
            'recommended_price': float(self.recommended_price),
            'confidence_score': self.confidence_score,
            'explanation': self.explanation,
            'algorithm_version': self.algorithm_version,
            'created_date': self.created_date.isoformat() if self.created_date else None
        }


class DataValidator:
    """Utility class for validating data integrity and business rules."""
    
    @staticmethod
    def validate_price_consistency(price_record: PriceRecord) -> List[str]:
        """Validate price record consistency and return list of warnings."""
        warnings = []
        
        # Check if normalized price differs significantly from raw price
        price_diff = abs(float(price_record.normalized_price) - float(price_record.raw_price))
        price_ratio = price_diff / float(price_record.raw_price)
        
        if price_ratio > 0.1:  # More than 10% difference
            warnings.append(f"Normalized price differs by {price_ratio:.1%} from raw price")
        
        # Check quality score consistency with anomaly flag
        if price_record.is_anomaly and price_record.quality_score > 0.8:
            warnings.append("High quality score for anomalous price may indicate data inconsistency")
        
        return warnings
    
    @staticmethod
    def validate_market_commodity_combination(market_id: int, commodity_id: int, 
                                            markets: List[Market], 
                                            commodities: List[Commodity]) -> bool:
        """Validate that market and commodity combination is valid."""
        market_exists = any(m.market_id == market_id and m.is_active for m in markets)
        commodity_exists = any(c.commodity_id == commodity_id and c.is_active for c in commodities)
        
        return market_exists and commodity_exists
    
    @staticmethod
    def validate_data_completeness(data: List[Dict[str, Any]], required_fields: List[str]) -> Dict[str, Any]:
        """Validate data completeness and return completeness metrics."""
        total_records = len(data)
        if total_records == 0:
            return {'completeness_score': 0.0, 'missing_fields': required_fields}
        
        field_completeness = {}
        for field in required_fields:
            non_null_count = sum(1 for record in data if record.get(field) is not None and record.get(field) != '')
            field_completeness[field] = non_null_count / total_records
        
        overall_completeness = sum(field_completeness.values()) / len(required_fields)
        
        missing_fields = [field for field, completeness in field_completeness.items() if completeness < 1.0]
        
        return {
            'completeness_score': overall_completeness,
            'field_completeness': field_completeness,
            'missing_fields': missing_fields,
            'total_records': total_records
        }