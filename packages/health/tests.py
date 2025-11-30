import pytest
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient


@pytest.fixture
def api_client():
    return APIClient()


@pytest.mark.django_db
class TestHealthChecks:

    def test_healthz_endpoint(self, api_client):
        """Test health check endpoint returns ok"""
        url = reverse('healthz')
        response = api_client.get(url)

        assert response.status_code == status.HTTP_200_OK
        assert response.json()['status'] == 'ok'
        assert 'service' in response.json()

    def test_readyz_endpoint(self, api_client):
        """Test readiness check endpoint"""
        url = reverse('readyz')
        response = api_client.get(url)

        assert response.status_code in [status.HTTP_200_OK, status.HTTP_503_SERVICE_UNAVAILABLE]
        assert 'status' in response.json()
        assert 'database' in response.json()

    def test_metrics_endpoint(self, api_client):
        """Test metrics endpoint"""
        url = reverse('metrics')
        response = api_client.get(url)

        assert response.status_code == status.HTTP_200_OK
        assert 'persons_count' in response.json()
        assert 'products_count' in response.json()
