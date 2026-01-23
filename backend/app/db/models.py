"""
SQLAlchemy database models.

Defines database tables for storing statistics and registered applications.
"""

from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    DateTime,
    Boolean,
    Text,
    JSON,
    Index,
)
from sqlalchemy.sql import func

from app.db import Base


class StatisticDB(Base):
    """
    Database model for storing statistics.
    
    Stores all types of statistics with a flexible schema supporting
    counter, time series, categorical, and status metrics.
    """
    
    __tablename__ = "statistics"
    
    # Primary key
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # Core fields (from BaseStatistic)
    source_app = Column(String(100), nullable=False, index=True)
    metric_name = Column(String(200), nullable=False, index=True)
    timestamp = Column(DateTime(timezone=True), nullable=False, index=True)
    unit = Column(String(50), nullable=False)
    aggregation_type = Column(String(20), nullable=False)
    visualization_hint = Column(String(50), nullable=False)
    
    # Flexible value storage
    numeric_value = Column(Float, nullable=True)  # For counter/timeseries
    string_value = Column(String(500), nullable=True)  # For status text
    json_value = Column(JSON, nullable=True)  # For categories and complex data
    
    # Time series specific
    interval = Column(String(20), nullable=True)  # hour, day, week, month
    
    # Categorical specific (stored in json_value as {"category_name": count})
    
    # Status specific
    status = Column(String(50), nullable=True)
    status_level = Column(String(20), nullable=True)  # success, warning, error, info
    message = Column(Text, nullable=True)
    
    # Optional metadata
    tags = Column(JSON, nullable=True)
    stat_metadata = Column(JSON, nullable=True)  # Renamed from 'metadata' to avoid SQLAlchemy conflict
    
    # Audit fields
    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    
    # Indexes for common queries
    __table_args__ = (
        Index('idx_source_metric', 'source_app', 'metric_name'),
        Index('idx_timestamp_app', 'timestamp', 'source_app'),
        Index('idx_created_at', 'created_at'),
    )
    
    def __repr__(self):
        return f"<StatisticDB(id={self.id}, app={self.source_app}, metric={self.metric_name})>"


class RegisteredAppDB(Base):
    """
    Database model for registered external applications.
    
    Stores information about applications that have registered
    to send or expose statistics.
    """
    
    __tablename__ = "registered_apps"
    
    # Primary key
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # Application identification
    app_name = Column(String(100), nullable=False, unique=True, index=True)
    app_url = Column(String(500), nullable=False)
    statistics_endpoint = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    
    # Status and timing
    is_active = Column(Boolean, nullable=False, default=True, index=True)
    collection_interval_minutes = Column(Integer, nullable=False, default=5)
    
    # Timestamps
    registered_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    last_collected = Column(DateTime(timezone=True), nullable=True)
    updated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )
    
    def __repr__(self):
        return f"<RegisteredAppDB(id={self.id}, name={self.app_name}, active={self.is_active})>"


class StatisticTypeEnum:
    """Enumeration of statistic types for easier identification."""
    
    COUNTER = "counter"
    TIMESERIES = "timeseries"
    CATEGORICAL = "categorical"
    STATUS = "status"
