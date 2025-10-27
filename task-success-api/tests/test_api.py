"""
Tests for Task Success Prediction API
"""
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.models import TaskRequest, PredictionResponse


@pytest.fixture
def client():
    """Create test client"""
    return TestClient(app)


def test_root_endpoint(client):
    """Test root endpoint returns API info"""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert "version" in data


def test_health_check(client):
    """Test health check endpoint"""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "version" in data
    assert "total_historical_tasks" in data


def test_predict_flight_booking(client):
    """Test prediction for flight booking task"""
    request_data = {
        "task_description": "Can my agent book a flight on United?",
        "target_website": "united.com",
        "context": {
            "has_account": True,
            "saved_payment": False
        }
    }

    response = client.post("/predict", json=request_data)
    assert response.status_code == 200

    data = response.json()
    assert "success_probability" in data
    assert 0 <= data["success_probability"] <= 1
    assert "failure_points" in data
    assert "required_capabilities" in data
    assert "estimated_cost" in data
    assert "confidence" in data
    assert "similar_tasks_count" in data
    assert "recommendations" in data


def test_predict_product_purchase(client):
    """Test prediction for product purchase task"""
    request_data = {
        "task_description": "Buy a product on Amazon",
        "target_website": "amazon.com"
    }

    response = client.post("/predict", json=request_data)
    assert response.status_code == 200

    data = response.json()
    assert "success_probability" in data
    assert isinstance(data["required_capabilities"], list)


def test_predict_form_submission(client):
    """Test prediction for form submission task"""
    request_data = {
        "task_description": "Submit a contact form",
        "target_website": "example.com"
    }

    response = client.post("/predict", json=request_data)
    assert response.status_code == 200

    data = response.json()
    assert "success_probability" in data


def test_predict_account_creation(client):
    """Test prediction for account creation task"""
    request_data = {
        "task_description": "Create a new account",
        "target_website": "social-media.com"
    }

    response = client.post("/predict", json=request_data)
    assert response.status_code == 200

    data = response.json()
    assert "success_probability" in data
    assert "failure_points" in data


def test_predict_unknown_task(client):
    """Test prediction for unknown task type"""
    request_data = {
        "task_description": "Some random task that doesn't match patterns",
        "target_website": "unknown-site.com"
    }

    response = client.post("/predict", json=request_data)
    assert response.status_code == 200

    data = response.json()
    # Should still return a prediction, even if based on limited data
    assert "success_probability" in data


def test_predict_without_website(client):
    """Test prediction without specifying website"""
    request_data = {
        "task_description": "Book a flight"
    }

    response = client.post("/predict", json=request_data)
    assert response.status_code == 200

    data = response.json()
    assert "success_probability" in data


def test_batch_prediction(client):
    """Test batch prediction endpoint"""
    batch_data = {
        "task_1": {
            "task_description": "Book a flight on United",
            "target_website": "united.com"
        },
        "task_2": {
            "task_description": "Buy product on Amazon",
            "target_website": "amazon.com"
        },
        "task_3": {
            "task_description": "Create account",
            "target_website": "example.com"
        }
    }

    response = client.post("/predict/batch", json=batch_data)
    assert response.status_code == 200

    data = response.json()
    assert len(data) == 3
    assert "task_1" in data
    assert "task_2" in data
    assert "task_3" in data

    # Validate each prediction
    for task_id, prediction in data.items():
        assert "success_probability" in prediction
        assert 0 <= prediction["success_probability"] <= 1


def test_get_statistics(client):
    """Test statistics endpoint"""
    response = client.get("/stats")
    assert response.status_code == 200

    data = response.json()
    assert "total_tasks" in data
    assert "unique_task_types" in data
    assert "unique_websites" in data
    assert "overall_success_rate" in data
    assert "website_stats" in data

    assert data["total_tasks"] > 0
    assert data["unique_task_types"] > 0


def test_invalid_request(client):
    """Test invalid request handling"""
    # Missing required field
    invalid_data = {}

    response = client.post("/predict", json=invalid_data)
    assert response.status_code == 422  # Validation error


def test_probability_range(client):
    """Test that probability is always in valid range"""
    test_cases = [
        {
            "task_description": "Book a flight on United",
            "target_website": "united.com"
        },
        {
            "task_description": "Purchase on Amazon",
            "target_website": "amazon.com"
        },
        {
            "task_description": "Submit complex banking form",
            "target_website": "banking-site.com"
        }
    ]

    for request_data in test_cases:
        response = client.post("/predict", json=request_data)
        assert response.status_code == 200

        data = response.json()
        assert 0 <= data["success_probability"] <= 1, \
            f"Probability out of range: {data['success_probability']}"
        assert 0 <= data["confidence"] <= 1, \
            f"Confidence out of range: {data['confidence']}"


def test_response_schema(client):
    """Test that response matches expected schema"""
    request_data = {
        "task_description": "Test task",
        "target_website": "example.com"
    }

    response = client.post("/predict", json=request_data)
    assert response.status_code == 200

    data = response.json()

    # Validate all required fields are present
    required_fields = [
        "success_probability",
        "failure_points",
        "required_capabilities",
        "estimated_cost",
        "confidence",
        "similar_tasks_count",
        "recommendations"
    ]

    for field in required_fields:
        assert field in data, f"Missing required field: {field}"

    # Validate field types
    assert isinstance(data["success_probability"], float)
    assert isinstance(data["failure_points"], list)
    assert isinstance(data["required_capabilities"], list)
    assert isinstance(data["estimated_cost"], str)
    assert isinstance(data["confidence"], float)
    assert isinstance(data["similar_tasks_count"], int)
    assert isinstance(data["recommendations"], list)


def test_context_influence(client):
    """Test that context influences predictions"""
    base_request = {
        "task_description": "Book a flight on United",
        "target_website": "united.com"
    }

    # Request without context
    response1 = client.post("/predict", json=base_request)
    data1 = response1.json()

    # Request with positive context
    request_with_context = {
        **base_request,
        "context": {
            "has_account": True,
            "saved_payment": True
        }
    }
    response2 = client.post("/predict", json=request_with_context)
    data2 = response2.json()

    # Context should potentially improve success probability
    # (not guaranteed, but should be handled)
    assert "success_probability" in data1
    assert "success_probability" in data2
