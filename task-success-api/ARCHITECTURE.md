# Task Success Prediction API - Architecture

## Overview

This API predicts the success probability of automated tasks before execution, using historical task data and similarity matching.

## Core Concept

**Don't provide patterns, provide probabilities.**

Instead of giving users documentation about "how to automate X", we give them:
- Probability that their specific task will succeed
- Specific failure points to watch for
- Required capabilities they need
- Cost estimates

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                       Client Application                     │
└───────────────────────┬─────────────────────────────────────┘
                        │
                        │ HTTP/JSON
                        ▼
┌─────────────────────────────────────────────────────────────┐
│                    FastAPI Application                       │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │   /predict   │  │    /stats    │  │   /health    │     │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘     │
│         │                  │                  │              │
│         └──────────────────┴──────────────────┘              │
│                            │                                 │
│                            ▼                                 │
│                  ┌──────────────────┐                       │
│                  │ Prediction Engine │                       │
│                  └──────────────────┘                       │
└───────────────────────────┬─────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                   Historical Task Database                   │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  Task History Entries:                                │  │
│  │  - task_type                                          │  │
│  │  - website                                            │  │
│  │  - success/failure                                    │  │
│  │  - failure_point                                      │  │
│  │  - capabilities_used                                  │  │
│  │  - cost, duration, complexity                         │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

## Components

### 1. API Layer (FastAPI)

**File:** `app/main.py`

Handles HTTP requests and responses. Provides endpoints:

- `POST /predict` - Single task prediction
- `POST /predict/batch` - Multiple task predictions
- `GET /stats` - Historical statistics
- `GET /health` - Health check

### 2. Prediction Engine

**File:** `app/prediction_engine.py`

Core intelligence of the system. Responsibilities:

- **Task Classification**: Categorizes tasks based on description
- **Similarity Matching**: Finds relevant historical tasks
- **Probability Calculation**: Weighted success rate based on similar tasks
- **Failure Analysis**: Identifies common failure points
- **Capability Detection**: Determines required features
- **Cost Estimation**: Predicts API costs
- **Recommendation Generation**: Provides actionable advice

### 3. Data Models

**File:** `app/models.py`

Pydantic models for type safety and validation:

- `TaskRequest` - Input model for predictions
- `PredictionResponse` - Output model with predictions
- `TaskHistoryEntry` - Historical task data structure
- `HealthResponse` - Health check response

### 4. Historical Data Store

**File:** `data/historical_tasks.json`

JSON database of task execution history. Each entry contains:

```json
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
```

## Prediction Algorithm

### Step 1: Task Classification

Extract task type from description using keyword matching:

- Flight booking: "book", "flight", "airline"
- Product purchase: "buy", "purchase", "order"
- Account creation: "create account", "sign up"
- Form submission: "form", "submit", "fill"
- Authentication: "login", "sign in"
- Information retrieval: "search", "find"

### Step 2: Similarity Scoring

For each historical task, calculate similarity:

```python
score = 0.0

# Task type match (50% weight)
if same_task_type:
    score += 0.5

# Website match (30% weight)
if same_website:
    score += 0.3

# Complexity similarity (20% weight)
score += 0.2 * (1 - abs(0.7 - complexity_score))
```

### Step 3: Weighted Probability

Calculate success probability using weighted average:

```python
total_weight = sum(similarity_scores)
success_rate = sum(similarity * success for similarity, entry) / total_weight
```

### Step 4: Failure Point Analysis

Count failure points weighted by similarity:

```python
for similarity, entry in similar_tasks:
    if not entry.success:
        failure_counter[entry.failure_point] += similarity

top_failures = most_common(failure_counter, 5)
```

### Step 5: Capability Detection

Identify required capabilities from similar tasks:

```python
for similarity, entry in similar_tasks:
    for capability in entry.capabilities_used:
        capability_counter[capability] += similarity

required = most_common(capability_counter, 8)
```

### Step 6: Cost Estimation

Weighted average of historical costs:

```python
avg_cost = sum(similarity * cost) / total_weight
```

### Step 7: Confidence Calculation

Based on amount of historical data:

```python
confidence = 0.5 + (similar_tasks_count / 100) * 0.45
confidence = min(0.95, confidence)  # Cap at 95%
```

## Data Flow

### Prediction Request Flow

```
1. Client sends TaskRequest
   ↓
2. FastAPI validates request
   ↓
3. PredictionEngine.predict() called
   ↓
4. Task classification (keyword matching)
   ↓
5. Find similar historical tasks
   ↓
6. Calculate similarity scores
   ↓
7. Sort by similarity
   ↓
8. Calculate weighted success probability
   ↓
9. Identify failure points
   ↓
10. Determine required capabilities
   ↓
11. Estimate costs
   ↓
12. Generate recommendations
   ↓
13. Return PredictionResponse
```

## Key Design Decisions

### 1. **Similarity-Based Approach**

Instead of training ML models, we use similarity matching. Benefits:
- Easy to understand and debug
- Works with small datasets
- Transparent to users
- Fast predictions

### 2. **Weighted Calculations**

All metrics use similarity-weighted averages:
- More similar tasks have more influence
- Reduces impact of outliers
- Better predictions with diverse data

### 3. **Conservative Estimates**

When data is limited:
- Return 50% probability
- Lower confidence scores
- Recommend caution

### 4. **JSON Data Store**

Simple file-based storage:
- Easy to inspect and modify
- No database setup required
- Can easily migrate to DB later

### 5. **Task Type Classification**

Keyword-based classification:
- Fast and efficient
- No training required
- Extensible with new patterns

## Scalability Considerations

### Current (MVP):
- In-memory data loading
- File-based JSON storage
- Single-process server
- ~10,000 tasks supported

### Future Scaling:

**For 100K+ tasks:**
- Use PostgreSQL or MongoDB
- Add caching layer (Redis)
- Index by task_type and website

**For high traffic:**
- Multiple API instances
- Load balancer
- Async workers for batch predictions

**For better predictions:**
- Add machine learning models
- Feature engineering
- Real-time learning from new data

## Extensibility

### Adding New Task Types

Edit `prediction_engine.py`, add patterns in `_classify_task()`:

```python
elif any(keyword in task_lower for keyword in ['new', 'task', 'keywords']):
    return 'new_task_type'
```

### Adding Custom Capabilities

Just include them in historical data:

```json
{
  "capabilities_used": ["new_capability", "custom_feature"]
}
```

### Custom Similarity Metrics

Override `_calculate_similarity()` method:

```python
def _calculate_similarity(self, entry, task_type, website):
    # Add custom logic here
    score = super()._calculate_similarity(entry, task_type, website)
    # Add domain-specific adjustments
    return score
```

## Security Considerations

- Input validation via Pydantic models
- CORS configured (customize for production)
- No authentication in MVP (add JWT/API keys)
- Rate limiting not implemented (add for production)

## Performance

- Average prediction time: < 50ms
- Batch predictions: Parallel processing capable
- Memory usage: ~10MB for 10K tasks
- Startup time: ~1 second

## Future Enhancements

1. **Machine Learning Integration**
   - Train models on historical data
   - Better task classification
   - Anomaly detection

2. **Real-time Learning**
   - Update predictions as tasks execute
   - Feedback loop for improvements
   - A/B testing of strategies

3. **Advanced Analytics**
   - Trend analysis over time
   - Success rate predictions by time of day
   - Seasonal patterns

4. **Integration APIs**
   - Webhooks for async predictions
   - Streaming predictions
   - GraphQL API

5. **Multi-step Tasks**
   - Break down complex tasks
   - Sequential probability calculation
   - Dependency analysis
