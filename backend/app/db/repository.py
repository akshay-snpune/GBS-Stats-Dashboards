"""
Repository layer for database operations.

Provides data access methods for statistics and registered applications.
"""

from datetime import datetime, timezone
from typing import List, Optional, Dict, Any

from sqlalchemy import desc, and_, or_
from sqlalchemy.orm import Session

from app.db.models import StatisticDB, RegisteredAppDB, StatisticTypeEnum
from app.models.signatures import (
    BaseStatistic,
    CounterStatistic,
    TimeSeriesStatistic,
    CategoricalStatistic,
    StatusStatistic,
)
from app.models.statistics import RegisteredApp


class StatisticRepository:
    """Repository for statistic database operations."""
    
    @staticmethod
    def create_statistic(db: Session, statistic: BaseStatistic) -> StatisticDB:
        """
        Create a new statistic in the database.
        
        Args:
            db: Database session
            statistic: Statistic to store
            
        Returns:
            Created database record
        """
        # Determine statistic type and extract fields
        db_stat = StatisticDB(
            source_app=statistic.source_app,
            metric_name=statistic.metric_name,
            timestamp=statistic.timestamp,
            unit=statistic.unit,
            aggregation_type=statistic.aggregation_type.value,
            visualization_hint=statistic.visualization_hint.value,
            tags=statistic.tags if hasattr(statistic, 'tags') else None,
            stat_metadata=statistic.metadata if hasattr(statistic, 'metadata') else None,
        )
        
        # Handle different statistic types
        if isinstance(statistic, StatusStatistic):
            db_stat.status = statistic.status
            db_stat.status_level = statistic.status_level
            db_stat.message = statistic.message
            db_stat.string_value = statistic.status
        elif isinstance(statistic, CategoricalStatistic):
            db_stat.json_value = statistic.categories
        elif isinstance(statistic, TimeSeriesStatistic):
            db_stat.numeric_value = float(statistic.value) if statistic.value is not None else None
            db_stat.interval = statistic.interval
        elif isinstance(statistic, CounterStatistic):
            db_stat.numeric_value = float(statistic.value) if statistic.value is not None else None
        else:
            # Generic BaseStatistic
            if isinstance(statistic.value, (int, float)):
                db_stat.numeric_value = float(statistic.value)
            elif isinstance(statistic.value, str):
                db_stat.string_value = statistic.value
            elif isinstance(statistic.value, dict):
                db_stat.json_value = statistic.value
            else:
                db_stat.string_value = str(statistic.value)
        
        db.add(db_stat)
        db.commit()
        db.refresh(db_stat)
        return db_stat
    
    @staticmethod
    def create_statistics_batch(db: Session, statistics: List[BaseStatistic]) -> List[StatisticDB]:
        """
        Create multiple statistics in a batch.
        
        Args:
            db: Database session
            statistics: List of statistics to store
            
        Returns:
            List of created database records
        """
        db_stats = []
        for stat in statistics:
            db_stat = StatisticRepository.create_statistic(db, stat)
            db_stats.append(db_stat)
        return db_stats
    
    @staticmethod
    def get_statistics(
        db: Session,
        source_app: Optional[str] = None,
        metric_name: Optional[str] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        limit: int = 1000,
        offset: int = 0,
    ) -> List[StatisticDB]:
        """
        Query statistics with filters.
        
        Args:
            db: Database session
            source_app: Filter by source application
            metric_name: Filter by metric name
            start_time: Filter by start timestamp
            end_time: Filter by end timestamp
            limit: Maximum number of results
            offset: Number of results to skip
            
        Returns:
            List of matching statistics
        """
        query = db.query(StatisticDB)
        
        if source_app:
            query = query.filter(StatisticDB.source_app == source_app)
        
        if metric_name:
            query = query.filter(StatisticDB.metric_name == metric_name)
        
        if start_time:
            query = query.filter(StatisticDB.timestamp >= start_time)
        
        if end_time:
            query = query.filter(StatisticDB.timestamp <= end_time)
        
        query = query.order_by(desc(StatisticDB.timestamp))
        query = query.limit(limit).offset(offset)
        
        return query.all()
    
    @staticmethod
    def get_statistic_by_id(db: Session, stat_id: int) -> Optional[StatisticDB]:
        """Get a single statistic by ID."""
        return db.query(StatisticDB).filter(StatisticDB.id == stat_id).first()
    
    @staticmethod
    def get_all_source_apps(db: Session) -> List[str]:
        """Get list of all unique source applications."""
        result = db.query(StatisticDB.source_app).distinct().all()
        return [row[0] for row in result]
    
    @staticmethod
    def get_metrics_by_app(db: Session, source_app: str) -> List[str]:
        """Get list of all metrics for a specific application."""
        result = (
            db.query(StatisticDB.metric_name)
            .filter(StatisticDB.source_app == source_app)
            .distinct()
            .all()
        )
        return [row[0] for row in result]
    
    @staticmethod
    def delete_old_statistics(db: Session, before_date: datetime) -> int:
        """
        Delete statistics older than specified date.
        
        Args:
            db: Database session
            before_date: Delete statistics before this date
            
        Returns:
            Number of deleted records
        """
        count = (
            db.query(StatisticDB)
            .filter(StatisticDB.timestamp < before_date)
            .delete()
        )
        db.commit()
        return count


class RegisteredAppRepository:
    """Repository for registered application database operations."""
    
    @staticmethod
    def create_app(db: Session, app: RegisteredApp) -> RegisteredAppDB:
        """
        Create a new registered application.
        
        Args:
            db: Database session
            app: Application to register
            
        Returns:
            Created database record
        """
        db_app = RegisteredAppDB(
            app_name=app.app_name,
            app_url=str(app.app_url),
            statistics_endpoint=app.statistics_endpoint,
            description=app.description,
            is_active=app.is_active,
            collection_interval_minutes=app.collection_interval_minutes,
            registered_at=app.registered_at,
            last_collected=app.last_collected,
        )
        
        db.add(db_app)
        db.commit()
        db.refresh(db_app)
        return db_app
    
    @staticmethod
    def get_app_by_name(db: Session, app_name: str) -> Optional[RegisteredAppDB]:
        """Get a registered application by name."""
        return db.query(RegisteredAppDB).filter(RegisteredAppDB.app_name == app_name).first()
    
    @staticmethod
    def get_all_apps(db: Session, active_only: bool = False) -> List[RegisteredAppDB]:
        """
        Get all registered applications.
        
        Args:
            db: Database session
            active_only: If True, return only active applications
            
        Returns:
            List of registered applications
        """
        query = db.query(RegisteredAppDB)
        
        if active_only:
            query = query.filter(RegisteredAppDB.is_active == True)
        
        return query.order_by(RegisteredAppDB.app_name).all()
    
    @staticmethod
    def update_app(db: Session, app_name: str, **kwargs) -> Optional[RegisteredAppDB]:
        """
        Update a registered application.
        
        Args:
            db: Database session
            app_name: Name of application to update
            **kwargs: Fields to update
            
        Returns:
            Updated application or None if not found
        """
        db_app = RegisteredAppRepository.get_app_by_name(db, app_name)
        if not db_app:
            return None
        
        for key, value in kwargs.items():
            if hasattr(db_app, key):
                setattr(db_app, key, value)
        
        db.commit()
        db.refresh(db_app)
        return db_app
    
    @staticmethod
    def update_last_collected(db: Session, app_name: str, timestamp: datetime) -> Optional[RegisteredAppDB]:
        """Update the last collected timestamp for an application."""
        return RegisteredAppRepository.update_app(db, app_name, last_collected=timestamp)
    
    @staticmethod
    def toggle_app_status(db: Session, app_name: str) -> Optional[RegisteredAppDB]:
        """Toggle the active status of an application."""
        db_app = RegisteredAppRepository.get_app_by_name(db, app_name)
        if not db_app:
            return None
        
        db_app.is_active = not db_app.is_active
        db.commit()
        db.refresh(db_app)
        return db_app
    
    @staticmethod
    def delete_app(db: Session, app_name: str) -> bool:
        """
        Delete a registered application.
        
        Args:
            db: Database session
            app_name: Name of application to delete
            
        Returns:
            True if deleted, False if not found
        """
        db_app = RegisteredAppRepository.get_app_by_name(db, app_name)
        if not db_app:
            return False
        
        db.delete(db_app)
        db.commit()
        return True
