# Quick Start Guide

## Installation

1. **Navigate to the project directory:**
   ```bash
   cd task-success-api
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

## Running the API

### Option 1: Using uvicorn directly
```bash
uvicorn app.main:app --reload
```

### Option 2: Using the main script
```bash
python app/main.py
```

The API will start at `http://localhost:8000`

## Quick Test

### 1. Check if the API is running:
```bash
curl http://localhost:8000/health
```

### 2. Make your first prediction:
```bash
curl -X POST "http://localhost:8000/predict" \
  -H "Content-Type: application/json" \
  -d '{
    "task_description": "Can my agent book a flight on United?",
    "target_website": "united.com"
  }'
```

### 3. Run the example client:
```bash
python examples/client_example.py
```

### 4. View API documentation:
Open your browser and go to:
- Interactive docs: http://localhost:8000/docs
- Alternative docs: http://localhost:8000/redoc

## Running Tests

```bash
pytest tests/ -v
```

## Example Response

When you make a prediction request, you'll get a response like:

```json
{
  "success_probability": 0.73,
  "failure_points": [
    "seat_selection",
    "payment_verification"
  ],
  "required_capabilities": [
    "handle_popups",
    "solve_captcha",
    "form_filling"
  ],
  "estimated_cost": "$0.23 in API calls",
  "confidence": 0.85,
  "similar_tasks_count": 147,
  "recommendations": [
    "Use pre-authenticated session",
    "Have payment method saved"
  ]
}
```

## Understanding the Response

- **success_probability**: The likelihood (0-1) that the task will succeed
- **failure_points**: Common points where similar tasks have failed
- **required_capabilities**: What tools/features your agent needs
- **estimated_cost**: Expected API costs based on historical data
- **confidence**: How confident the API is in this prediction
- **similar_tasks_count**: How many similar tasks were analyzed
- **recommendations**: Specific advice to improve success rate

## Next Steps

1. Add your own historical task data to `data/historical_tasks.json`
2. Integrate the API into your automation workflow
3. Use predictions to decide whether to attempt a task
4. Track your actual results to improve the model

## Troubleshooting

**API won't start:**
- Make sure all dependencies are installed: `pip install -r requirements.txt`
- Check that port 8000 is not already in use

**No predictions returned:**
- The API uses sample data by default
- Add your own historical data for better predictions

**Low confidence scores:**
- Add more historical task data
- Ensure your task descriptions match historical patterns
