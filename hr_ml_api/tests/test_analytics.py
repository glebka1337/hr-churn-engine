import unittest
from unittest.mock import MagicMock, AsyncMock
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.services.analytics import AnalyticsService
from src.schemas.analytics import DepartmentAttritionMetric

class TestAnalyticsService(unittest.IsolatedAsyncioTestCase):
    async def test_cache_hit(self):
        # Arrange
        mock_repo = MagicMock()
        mock_cache = MagicMock()
        
        # Cache returns data
        cached_data = [{
            "department": "Sales",
            "job_role": "Manager",
            "total_employees": 10,
            "attrition_count": 1,
            "attrition_rate_percent": 10.0,
            "avg_income": 5000.0,
            "avg_work_life_balance": 3.0,
            "avg_years_at_company": 5.0
        }]
        mock_cache.get = AsyncMock(return_value=cached_data)
        
        service = AnalyticsService(mock_repo, mock_cache)
        
        # Act
        result = await service.get_department_metrics()
        
        # Assert
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0].department, "Sales")
        mock_cache.get.assert_called_once()
        mock_repo.get_department_metrics.assert_not_called()

    async def test_cache_miss(self):
        # Arrange
        mock_repo = MagicMock()
        mock_cache = MagicMock()
        
        # Cache miss
        mock_cache.get = AsyncMock(return_value=None)
        mock_cache.set = AsyncMock()
        
        # Repo returns data
        db_data = [DepartmentAttritionMetric(
            department="IT",
            job_role="Dev",
            total_employees=5,
            attrition_count=0,
            attrition_rate_percent=0.0,
            avg_income=4000.0,
            avg_work_life_balance=4.0,
            avg_years_at_company=2.0
        )]
        mock_repo.get_department_metrics = AsyncMock(return_value=db_data)
        
        service = AnalyticsService(mock_repo, mock_cache)
        
        # Act
        result = await service.get_department_metrics()
        
        # Assert
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0].department, "IT")
        mock_cache.get.assert_called_once()
        mock_repo.get_department_metrics.assert_called_once()
        mock_cache.set.assert_called_once()
