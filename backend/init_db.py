#!/usr/bin/env python3
"""
Database initialization and management script.

Usage:
    python init_db.py                    # Initialize database
    python init_db.py --drop             # Drop and recreate database
    python init_db.py --load-test-data   # Load test data
"""

import argparse
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from app.db import init_db, drop_db, get_db_context
from app.utils.logger import setup_logger

logger = setup_logger(__name__)


def initialize_database(drop_first: bool = False):
    """
    Initialize the database.
    
    Args:
        drop_first: If True, drop all tables before creating
    """
    try:
        if drop_first:
            logger.warning("Dropping all database tables...")
            drop_db()
            logger.info("✓ Database tables dropped")
        
        logger.info("Creating database tables...")
        init_db()
        logger.info("✓ Database tables created successfully")
        
        # Verify tables were created
        with get_db_context() as db:
            from app.db.models import StatisticDB, RegisteredAppDB
            
            stat_count = db.query(StatisticDB).count()
            app_count = db.query(RegisteredAppDB).count()
            
            logger.info(f"✓ Statistics table ready ({stat_count} records)")
            logger.info(f"✓ Registered apps table ready ({app_count} records)")
        
        return True
        
    except Exception as e:
        logger.error(f"✗ Database initialization failed: {e}")
        return False


def load_test_data():
    """Load test data into the database."""
    try:
        import json
        from datetime import datetime, timezone
        from app.db.repository import StatisticRepository, RegisteredAppRepository
        from app.models.signatures import (
            BaseStatistic,
            CounterStatistic,
            TimeSeriesStatistic,
            CategoricalStatistic,
            StatusStatistic,
        )
        from app.models.statistics import RegisteredApp
        
        # Load sample data file
        sample_data_path = Path(__file__).parent.parent / "sample_data.json"
        if not sample_data_path.exists():
            logger.warning(f"Sample data file not found: {sample_data_path}")
            return False
        
        with open(sample_data_path, 'r') as f:
            data = json.load(f)
        
        logger.info("Loading test data into database...")
        
        with get_db_context() as db:
            # Load statistics
            ingested_count = 0
            failed_count = 0
            
            for stat_data in data.get('statistics', []):
                try:
                    # Determine type and create appropriate model
                    if "categories" in stat_data:
                        stat = CategoricalStatistic(**stat_data)
                    elif "status" in stat_data:
                        stat = StatusStatistic(**stat_data)
                    elif "interval" in stat_data:
                        stat = TimeSeriesStatistic(**stat_data)
                    elif isinstance(stat_data.get("value"), (int, float)):
                        stat = CounterStatistic(**stat_data)
                    else:
                        stat = BaseStatistic(**stat_data)
                    
                    StatisticRepository.create_statistic(db, stat)
                    ingested_count += 1
                    
                except Exception as e:
                    logger.error(f"Failed to load statistic: {e}")
                    failed_count += 1
            
            logger.info(f"✓ Loaded {ingested_count} statistics ({failed_count} failed)")
        
        logger.info("✓ Test data loaded successfully")
        return True
        
    except Exception as e:
        logger.error(f"✗ Failed to load test data: {e}")
        return False


def main():
    """Main function."""
    parser = argparse.ArgumentParser(
        description="Initialize and manage the GBS Statistics database"
    )
    parser.add_argument(
        "--drop",
        action="store_true",
        help="Drop existing tables before creating new ones",
    )
    parser.add_argument(
        "--load-test-data",
        action="store_true",
        help="Load test data from sample_data.json",
    )
    
    args = parser.parse_args()
    
    # Initialize database
    success = initialize_database(drop_first=args.drop)
    if not success:
        sys.exit(1)
    
    # Load test data if requested
    if args.load_test_data:
        success = load_test_data()
        if not success:
            sys.exit(1)
    
    logger.info("✓ Database initialization complete!")
    logger.info("")
    logger.info("Next steps:")
    logger.info("  1. Start the backend: cd backend && uvicorn app.main:app --reload")
    logger.info("  2. Start the frontend: cd frontend && npm run dev")
    logger.info("  3. Open http://localhost:5173")


if __name__ == "__main__":
    main()
