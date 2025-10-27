# Task Success Prediction API

A FastAPI-based service that predicts the success probability of automated tasks **before** you execute them. Instead of providing patterns, it provides **probabilities** based on historical execution data.

## 🎯 The Problem

When building automation agents, you never know if a task will succeed until you try it. This wastes time, money, and resources.

## 💡 The Solution

**Don't provide patterns, provide probabilities.**

Ask the API: "Can my agent book a flight on United?" and get:

```json
{
  "success_probability": 0.73,
  "failure_points": ["seat_selection", "payment_verification"],
  "required_capabilities": ["handle_popups", "solve_captcha"],
  "estimated_cost": "$0.23 in API calls",
  "confidence": 0.85,
  "similar_tasks_count": 147,
  "recommendations": [
    "Use pre-authenticated session",
    "Have payment method saved"
  ]
}
```

## 🌟 Why This Is Genius

1. **Easier to build**: Just need success/failure data from task executions
2. **Clear value prop**: Know before you try
3. **Monetization**: Charge for predictions AND solutions
4. **Actionable insights**: Get specific failure points and required capabilities

## 🚀 Quick Start

### Installation

```bash
cd task-success-api
pip install -r requirements.txt
```

### Run the API

```bash
# Start the server
python -m uvicorn app.main:app --reload

# Or use the main script
python app/main.py
```

The API will be available at `http://localhost:8000`

- **API Docs**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health

### Example Usage

#### Using cURL

```bash
# Predict flight booking success
curl -X POST "http://localhost:8000/predict" \
  -H "Content-Type: application/json" \
  -d '{
    "task_description": "Can my agent book a flight on United?",
    "target_website": "united.com",
    "context": {
      "has_account": true,
      "saved_payment": false
    }
  }'
```

#### Using Python

```python
import requests

# Make a prediction request
response = requests.post(
    "http://localhost:8000/predict",
    json={
        "task_description": "Can my agent book a flight on United?",
        "target_website": "united.com",
        "context": {
            "has_account": True,
            "saved_payment": False
        }
    }
)

prediction = response.json()
print(f"Success Probability: {prediction['success_probability']}")
print(f"Estimated Cost: {prediction['estimated_cost']}")
print(f"Failure Points: {prediction['failure_points']}")
print(f"Required Capabilities: {prediction['required_capabilities']}")
```

#### Using the example client

```bash
python examples/client_example.py
```

## 📊 API Endpoints

### `POST /predict`

Predict success probability for a single task.

**Request Body:**
```json
{
  "task_description": "string (required)",
  "target_website": "string (optional)",
  "context": {
    "additional": "context data"
  }
}
```

**Response:**
```json
{
  "success_probability": 0.73,
  "failure_points": ["seat_selection", "payment_verification"],
  "required_capabilities": ["handle_popups", "solve_captcha"],
  "estimated_cost": "$0.23 in API calls",
  "confidence": 0.85,
  "similar_tasks_count": 147,
  "recommendations": ["Use pre-authenticated session"]
}
```

### `POST /predict/batch`

Predict success for multiple tasks at once.

**Request Body:**
```json
{
  "task_1": {
    "task_description": "Book a flight",
    "target_website": "united.com"
  },
  "task_2": {
    "task_description": "Purchase product",
    "target_website": "amazon.com"
  }
}
```

### `GET /stats`

Get statistics about historical task data.

**Response:**
```json
{
  "total_tasks": 147,
  "unique_task_types": 5,
  "unique_websites": 12,
  "overall_success_rate": 0.68,
  "website_stats": {
    "united.com": {
      "total": 40,
      "success_rate": 0.73,
      "avg_cost": 0.21
    }
  }
}
```

### `GET /health`

Health check endpoint.

## 🧪 How It Works

1. **Task Classification**: Analyzes task description to categorize the task type (flight booking, form submission, etc.)

2. **Historical Matching**: Finds similar historical tasks based on:
   - Task type
   - Target website
   - Complexity level

3. **Probability Calculation**: Computes weighted success probability based on similarity scores

4. **Failure Analysis**: Identifies most common failure points from similar tasks

5. **Capability Detection**: Determines required capabilities (CAPTCHA solving, popup handling, etc.)

6. **Cost Estimation**: Calculates expected API costs based on historical data

7. **Recommendations**: Generates actionable advice to improve success rate

## 📁 Project Structure

```
task-success-api/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI application
│   ├── models.py            # Pydantic models
│   └── prediction_engine.py # Core prediction logic
├── data/
│   └── historical_tasks.json # Historical task data
├── examples/
│   └── client_example.py    # Example client usage
├── tests/
│   └── test_api.py          # API tests
├── requirements.txt
└── README.md
```

## 🔧 Configuration

### Adding Historical Data

The system learns from historical task executions. Add your data to `data/historical_tasks.json`:

```json
[
  {
    "task_type": "flight_booking",
    "website": "united.com",
    "success": true,
    "failure_point": null,
    "capabilities_used": ["handle_popups", "form_filling"],
    "cost": 0.18,
    "duration": 45.2,
    "complexity_score": 0.7,
    "metadata": {}
  }
]
```

### Supported Task Types

- `flight_booking`: Airline ticket purchases
- `product_purchase`: E-commerce transactions
- `form_submission`: Generic form filling
- `account_creation`: User registration
- `authentication`: Login/sign-in
- `information_retrieval`: Search and data extraction

## 🧪 Testing

```bash
# Run tests
pytest tests/

# Run with coverage
pytest --cov=app tests/
```

## 🎯 Use Cases

1. **Pre-flight Validation**: Check if a task is likely to succeed before wasting resources
2. **Cost Estimation**: Budget API costs for automation projects
3. **Capability Planning**: Know what tools/capabilities you'll need
4. **Risk Assessment**: Identify high-risk tasks that need manual review
5. **Optimization**: Get recommendations to improve success rates

## 💰 Monetization Opportunities

1. **Prediction API**: Charge per prediction request
2. **Premium Features**: Detailed analytics, custom models
3. **Solution Marketplace**: Sell proven automation solutions
4. **Consultation**: Help customers optimize their automation pipelines

## 🛣️ Roadmap

- [ ] Machine learning models for better predictions
- [ ] Real-time learning from new task executions
- [ ] Multi-step task analysis
- [ ] Integration with popular automation frameworks
- [ ] Dashboard for analytics
- [ ] Webhook support for async predictions

## 📝 License

MIT License

## 🤝 Contributing

Contributions welcome! Please read our contributing guidelines first.

## 📧 Support

For issues and questions, please open an issue on GitHub.

---

**Built with ❤️ for automation engineers**
