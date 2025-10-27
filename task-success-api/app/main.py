"""
Task Success Prediction API

A FastAPI application that predicts the success probability of automated tasks
based on historical execution data.
"""
from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn
from typing import Dict, Any

from app.models import TaskRequest, PredictionResponse, HealthResponse
from app.prediction_engine import PredictionEngine

# Initialize FastAPI app
app = FastAPI(
    title="Task Success Prediction API",
    description="Predict task success probability before execution",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize prediction engine
prediction_engine = PredictionEngine()


@app.get("/", response_model=Dict[str, str])
async def root():
    """Root endpoint with API information"""
    return {
        "message": "Task Success Prediction API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    stats = prediction_engine.get_stats()
    return HealthResponse(
        status="healthy",
        version="1.0.0",
        total_historical_tasks=stats['total_tasks']
    )


@app.post("/predict", response_model=PredictionResponse)
async def predict_task_success(request: TaskRequest):
    """
    Predict the success probability of a task

    This endpoint analyzes the task description and historical data to provide:
    - Success probability (0-1)
    - Potential failure points
    - Required capabilities
    - Estimated API costs
    - Recommendations for improvement

    Args:
        request: TaskRequest containing task description and optional context

    Returns:
        PredictionResponse with detailed prediction information

    Example:
        POST /predict
        {
            "task_description": "Can my agent book a flight on United?",
            "target_website": "united.com"
        }
    """
    try:
        prediction = prediction_engine.predict(request)
        return prediction
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Prediction failed: {str(e)}"
        )


@app.get("/stats", response_model=Dict[str, Any])
async def get_statistics():
    """
    Get statistics about historical task data

    Returns aggregated statistics including:
    - Total number of tasks
    - Success rates by website
    - Average costs
    - Task type distributions
    """
    try:
        stats = prediction_engine.get_stats()
        return stats
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve statistics: {str(e)}"
        )


@app.post("/predict/batch", response_model=Dict[str, PredictionResponse])
async def predict_batch(requests: Dict[str, TaskRequest]):
    """
    Predict success for multiple tasks at once

    Args:
        requests: Dictionary mapping task IDs to TaskRequest objects

    Returns:
        Dictionary mapping task IDs to PredictionResponse objects
    """
    try:
        results = {}
        for task_id, request in requests.items():
            results[task_id] = prediction_engine.predict(request)
        return results
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Batch prediction failed: {str(e)}"
        )


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler"""
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "detail": "An unexpected error occurred",
            "error": str(exc)
        }
    )


if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
