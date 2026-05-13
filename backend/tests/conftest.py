import pytest
from fastapi.testclient import TestClient


@pytest.fixture
def sample_transaction_payload():
    """Sample transaction payload for testing."""
    return {
        "transaction_id": "txn_test_001",
        "amount": 500.00,
        "currency": "USD",
        "merchant_id": "merch_123",
        "merchant_category_code": "5411",
        "card_bin": "453201",
        "card_last4": "1234",
        "card_issuer_country": "US",
        "device_fingerprint": "fp_abc123",
        "shipping_country": "US",
        "ip_address": "192.168.1.1",
        "timestamp": "2026-05-13T10:00:00Z"
    }


@pytest.fixture
def sample_high_risk_payload():
    """High-risk transaction payload for testing."""
    return {
        "transaction_id": "txn_high_risk_001",
        "amount": 5000.00,
        "currency": "USD",
        "merchant_id": "merch_123",
        "merchant_category_code": "6051",
        "card_bin": "453201",
        "card_last4": "1234",
        "card_issuer_country": "US",
        "device_fingerprint": "fp_new_device",
        "shipping_country": "CN",
        "ip_address": "192.168.1.1",
        "timestamp": "2026-05-13T02:00:00Z"
    }


@pytest.fixture
def mock_supabase_client(mocker):
    """Mock Supabase client for testing."""
    mock = mocker.patch("app.services.audit.get_supabase_client")
    mock.return_value = mocker.MagicMock()
    return mock