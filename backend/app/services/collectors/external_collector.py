"""
External statistics collector service.

Responsible for collecting statistics from registered external applications.
"""

from typing import List
import httpx

from app.models.signatures import BaseStatistic
from app.models.statistics import RegisteredApp
from app.config import settings
from app.utils.logger import setup_logger

logger = setup_logger(__name__)


class ExternalCollector:
    """
    Service for collecting statistics from external applications.
    
    This service polls registered applications and retrieves their statistics
    following the defined signature contracts.
    """
    
    def __init__(self) -> None:
        """Initialize the external collector."""
        self.timeout = settings.external_app_timeout_seconds
    
    async def collect_from_app(
        self,
        app: RegisteredApp,
    ) -> List[BaseStatistic]:
        """
        Collect statistics from a single registered application.
        
        Args:
            app: Registered application to collect from
            
        Returns:
            List of collected statistics
            
        Raises:
            httpx.HTTPError: If the collection fails
        """
        full_url = f"{app.app_url}{app.statistics_endpoint}"
        
        logger.info(f"Collecting statistics from {app.app_name} at {full_url}")
        
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(full_url)
                response.raise_for_status()
                
                data = response.json()
                
                # Parse statistics based on their type
                statistics: List[BaseStatistic] = []
                for stat_data in data.get("statistics", []):
                    try:
                        stat = BaseStatistic(**stat_data)
                        statistics.append(stat)
                    except Exception as e:
                        logger.error(
                            f"Failed to parse statistic from {app.app_name}: {e}"
                        )
                        continue
                
                logger.info(
                    f"Collected {len(statistics)} statistics from {app.app_name}"
                )
                return statistics
                
        except httpx.HTTPError as e:
            logger.error(f"Failed to collect from {app.app_name}: {e}")
            raise
    
    async def collect_from_all(
        self,
        apps: List[RegisteredApp],
    ) -> dict[str, List[BaseStatistic]]:
        """
        Collect statistics from all registered applications.
        
        Args:
            apps: List of registered applications
            
        Returns:
            Dictionary mapping app_name to list of statistics
        """
        results: dict[str, List[BaseStatistic]] = {}
        
        for app in apps:
            if not app.is_active:
                continue
            
            try:
                statistics = await self.collect_from_app(app)
                results[app.app_name] = statistics
            except Exception as e:
                logger.error(f"Collection failed for {app.app_name}: {e}")
                results[app.app_name] = []
        
        return results


# Singleton instance
external_collector = ExternalCollector()
