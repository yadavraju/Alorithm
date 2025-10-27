"""
Data models for Task Success Prediction API
"""
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field


class TaskRequest(BaseModel):
    """Request model for task prediction"""
    task_description: str = Field(..., description="Description of the task to be performed")
    target_website: Optional[str] = Field(None, description="Target website domain")
    context: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Additional context")

    class Config:
        json_schema_extra = {
            "example": {
                "task_description": "Can my agent book a flight on United?",
                "target_website": "united.com",
                "context": {
                    "has_account": True,
                    "saved_payment": False
                }
            }
        }


class PredictionResponse(BaseModel):
    """Response model for task prediction"""
    success_probability: float = Field(..., ge=0, le=1, description="Probability of task success (0-1)")
    failure_points: List[str] = Field(default_factory=list, description="Potential points of failure")
    required_capabilities: List[str] = Field(default_factory=list, description="Capabilities needed to complete task")
    estimated_cost: str = Field(..., description="Estimated cost in API calls")
    confidence: float = Field(..., ge=0, le=1, description="Confidence in prediction (0-1)")
    similar_tasks_count: int = Field(..., description="Number of similar historical tasks")
    recommendations: List[str] = Field(default_factory=list, description="Recommendations to improve success rate")

    class Config:
        json_schema_extra = {
            "example": {
                "success_probability": 0.73,
                "failure_points": ["seat_selection", "payment_verification"],
                "required_capabilities": ["handle_popups", "solve_captcha"],
                "estimated_cost": "$0.23 in API calls",
                "confidence": 0.85,
                "similar_tasks_count": 147,
                "recommendations": ["Use pre-authenticated session", "Have payment method saved"]
            }
        }


class TaskHistoryEntry(BaseModel):
    """Historical task execution data"""
    task_type: str
    website: str
    success: bool
    failure_point: Optional[str] = None
    capabilities_used: List[str] = Field(default_factory=list)
    cost: float  # in dollars
    duration: float  # in seconds
    complexity_score: float  # 0-1
    metadata: Dict[str, Any] = Field(default_factory=dict)


class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    version: str
    total_historical_tasks: int
