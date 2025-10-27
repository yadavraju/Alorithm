"""
Task Success Prediction Engine

Uses historical task data to predict success probability and identify potential issues.
"""
import re
from typing import List, Tuple, Dict, Any
from collections import defaultdict, Counter
import json
from pathlib import Path

from app.models import TaskRequest, PredictionResponse, TaskHistoryEntry


class PredictionEngine:
    """Engine for predicting task success based on historical data"""

    def __init__(self, data_path: str = "data/historical_tasks.json"):
        self.data_path = Path(data_path)
        self.historical_data: List[TaskHistoryEntry] = []
        self.task_patterns: Dict[str, List[TaskHistoryEntry]] = defaultdict(list)
        self.website_stats: Dict[str, Dict[str, Any]] = defaultdict(lambda: {
            'total': 0,
            'success': 0,
            'failures': Counter(),
            'capabilities': Counter(),
            'avg_cost': 0.0
        })
        self.load_historical_data()
        self._build_indices()

    def load_historical_data(self):
        """Load historical task data from JSON file"""
        if self.data_path.exists():
            with open(self.data_path, 'r') as f:
                data = json.load(f)
                self.historical_data = [TaskHistoryEntry(**entry) for entry in data]
        else:
            # Initialize with sample data if file doesn't exist
            self._create_sample_data()

    def _create_sample_data(self):
        """Create sample historical data for demonstration"""
        sample_data = [
            # Flight booking scenarios
            TaskHistoryEntry(
                task_type="flight_booking",
                website="united.com",
                success=True,
                capabilities_used=["handle_popups", "form_filling"],
                cost=0.18,
                duration=45.2,
                complexity_score=0.7
            ),
            TaskHistoryEntry(
                task_type="flight_booking",
                website="united.com",
                success=False,
                failure_point="payment_verification",
                capabilities_used=["handle_popups", "form_filling", "solve_captcha"],
                cost=0.25,
                duration=62.5,
                complexity_score=0.8
            ),
            TaskHistoryEntry(
                task_type="flight_booking",
                website="united.com",
                success=True,
                capabilities_used=["handle_popups", "solve_captcha", "form_filling"],
                cost=0.22,
                duration=51.3,
                complexity_score=0.75
            ),
            TaskHistoryEntry(
                task_type="flight_booking",
                website="united.com",
                success=False,
                failure_point="seat_selection",
                capabilities_used=["handle_popups", "form_filling"],
                cost=0.20,
                duration=48.0,
                complexity_score=0.72
            ),
            # E-commerce scenarios
            TaskHistoryEntry(
                task_type="product_purchase",
                website="amazon.com",
                success=True,
                capabilities_used=["form_filling", "click_navigation"],
                cost=0.12,
                duration=28.5,
                complexity_score=0.5
            ),
            TaskHistoryEntry(
                task_type="product_purchase",
                website="amazon.com",
                success=False,
                failure_point="payment_processing",
                capabilities_used=["form_filling", "click_navigation", "handle_popups"],
                cost=0.15,
                duration=35.2,
                complexity_score=0.6
            ),
            # Form submission scenarios
            TaskHistoryEntry(
                task_type="form_submission",
                website="generic-form.com",
                success=True,
                capabilities_used=["form_filling"],
                cost=0.08,
                duration=15.0,
                complexity_score=0.3
            ),
            TaskHistoryEntry(
                task_type="form_submission",
                website="complex-form.com",
                success=False,
                failure_point="captcha_verification",
                capabilities_used=["form_filling", "solve_captcha"],
                cost=0.18,
                duration=42.0,
                complexity_score=0.7
            ),
            # Account creation
            TaskHistoryEntry(
                task_type="account_creation",
                website="social-media.com",
                success=True,
                capabilities_used=["form_filling", "email_verification", "handle_popups"],
                cost=0.16,
                duration=38.0,
                complexity_score=0.65
            ),
            TaskHistoryEntry(
                task_type="account_creation",
                website="banking-site.com",
                success=False,
                failure_point="identity_verification",
                capabilities_used=["form_filling", "document_upload", "solve_captcha"],
                cost=0.28,
                duration=72.0,
                complexity_score=0.9
            ),
        ]

        # Add more variations
        for i in range(30):
            sample_data.append(TaskHistoryEntry(
                task_type="flight_booking",
                website="united.com",
                success=i % 3 != 0,  # ~67% success rate
                failure_point="payment_verification" if i % 5 == 0 else "seat_selection" if i % 7 == 0 else None,
                capabilities_used=["handle_popups", "form_filling"] + (["solve_captcha"] if i % 4 == 0 else []),
                cost=0.15 + (i % 10) * 0.01,
                duration=40.0 + (i % 20),
                complexity_score=0.6 + (i % 30) * 0.01
            ))

        self.historical_data = sample_data

        # Save to file
        self.data_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.data_path, 'w') as f:
            json.dump([entry.dict() for entry in sample_data], f, indent=2)

    def _build_indices(self):
        """Build indices for fast lookup"""
        for entry in self.historical_data:
            self.task_patterns[entry.task_type].append(entry)

            # Update website statistics
            stats = self.website_stats[entry.website]
            stats['total'] += 1
            if entry.success:
                stats['success'] += 1
            else:
                if entry.failure_point:
                    stats['failures'][entry.failure_point] += 1

            for cap in entry.capabilities_used:
                stats['capabilities'][cap] += 1

            # Update average cost
            stats['avg_cost'] = (stats['avg_cost'] * (stats['total'] - 1) + entry.cost) / stats['total']

    def _classify_task(self, task_description: str, website: str) -> str:
        """Classify the task type from description"""
        task_lower = task_description.lower()

        # Pattern matching for task classification
        if any(keyword in task_lower for keyword in ['book', 'flight', 'airline', 'ticket']):
            return 'flight_booking'
        elif any(keyword in task_lower for keyword in ['buy', 'purchase', 'order', 'cart', 'checkout']):
            return 'product_purchase'
        elif any(keyword in task_lower for keyword in ['create account', 'sign up', 'register', 'signup']):
            return 'account_creation'
        elif any(keyword in task_lower for keyword in ['form', 'submit', 'fill']):
            return 'form_submission'
        elif any(keyword in task_lower for keyword in ['login', 'sign in', 'authenticate']):
            return 'authentication'
        elif any(keyword in task_lower for keyword in ['search', 'find', 'look for']):
            return 'information_retrieval'
        else:
            return 'general_task'

    def _calculate_similarity(self, entry: TaskHistoryEntry, task_type: str, website: str) -> float:
        """Calculate similarity score between historical entry and current request"""
        score = 0.0

        # Task type match (most important)
        if entry.task_type == task_type:
            score += 0.5

        # Website match
        if entry.website == website:
            score += 0.3
        elif website and entry.website.split('.')[-1] == website.split('.')[-1]:  # Same TLD
            score += 0.1

        # Complexity consideration
        score += 0.2 * (1 - abs(0.7 - entry.complexity_score))  # Prefer medium complexity

        return score

    def predict(self, request: TaskRequest) -> PredictionResponse:
        """
        Predict task success probability

        Args:
            request: Task request containing description and context

        Returns:
            PredictionResponse with probability, failure points, capabilities, and cost
        """
        task_type = self._classify_task(request.task_description, request.target_website or "")
        website = request.target_website or "unknown"

        # Find similar historical tasks
        similar_tasks = []
        for entry in self.historical_data:
            similarity = self._calculate_similarity(entry, task_type, website)
            if similarity > 0.3:  # Threshold for relevance
                similar_tasks.append((similarity, entry))

        # Sort by similarity
        similar_tasks.sort(reverse=True, key=lambda x: x[0])
        top_similar = similar_tasks[:50]  # Consider top 50 most similar

        if not top_similar:
            # No historical data - return conservative estimate
            return PredictionResponse(
                success_probability=0.5,
                failure_points=["unknown_challenges"],
                required_capabilities=["basic_navigation", "form_filling"],
                estimated_cost="$0.15-0.30 in API calls",
                confidence=0.3,
                similar_tasks_count=0,
                recommendations=["No historical data available", "Consider manual testing first"]
            )

        # Calculate weighted success rate
        total_weight = sum(sim for sim, _ in top_similar)
        weighted_success = sum(sim for sim, entry in top_similar if entry.success) / total_weight

        # Identify common failure points
        failure_counter = Counter()
        for sim, entry in top_similar:
            if not entry.success and entry.failure_point:
                failure_counter[entry.failure_point] += sim

        top_failures = [fp for fp, _ in failure_counter.most_common(5)]

        # Determine required capabilities
        capability_counter = Counter()
        for sim, entry in top_similar:
            for cap in entry.capabilities_used:
                capability_counter[cap] += sim

        required_capabilities = [cap for cap, _ in capability_counter.most_common(8)]

        # Estimate cost
        weighted_cost = sum(sim * entry.cost for sim, entry in top_similar) / total_weight
        cost_range = f"${weighted_cost:.2f}"
        if len(top_similar) > 5:
            costs = [entry.cost for _, entry in top_similar[:10]]
            min_cost, max_cost = min(costs), max(costs)
            if max_cost - min_cost > 0.05:
                cost_range = f"${min_cost:.2f}-${max_cost:.2f} in API calls"
            else:
                cost_range = f"${weighted_cost:.2f} in API calls"
        else:
            cost_range = f"${weighted_cost:.2f} in API calls"

        # Calculate confidence based on data quality
        confidence = min(0.95, 0.5 + (len(top_similar) / 100) * 0.45)

        # Generate recommendations
        recommendations = []
        if weighted_success < 0.6:
            recommendations.append("Task has lower success rate - consider alternative approaches")
        if "solve_captcha" in required_capabilities:
            recommendations.append("CAPTCHA solving may be required - ensure capability is available")
        if "payment_verification" in top_failures:
            recommendations.append("Use pre-authenticated payment methods to avoid verification issues")
        if "seat_selection" in top_failures:
            recommendations.append("Seat selection can be problematic - may need manual intervention")
        if weighted_cost > 0.25:
            recommendations.append("Task may be costly - consider batch processing if possible")

        # Apply context-based adjustments
        if request.context:
            if request.context.get('has_account'):
                weighted_success *= 1.1  # Slight boost
            if request.context.get('saved_payment'):
                weighted_success *= 1.05
                if "payment_verification" in top_failures:
                    top_failures.remove("payment_verification")

        # Ensure probability is in valid range
        weighted_success = max(0.0, min(1.0, weighted_success))

        return PredictionResponse(
            success_probability=round(weighted_success, 2),
            failure_points=top_failures,
            required_capabilities=required_capabilities,
            estimated_cost=cost_range,
            confidence=round(confidence, 2),
            similar_tasks_count=len(similar_tasks),
            recommendations=recommendations if recommendations else ["Task appears straightforward based on historical data"]
        )

    def get_stats(self) -> Dict[str, Any]:
        """Get statistics about historical data"""
        return {
            'total_tasks': len(self.historical_data),
            'unique_task_types': len(self.task_patterns),
            'unique_websites': len(self.website_stats),
            'overall_success_rate': sum(1 for e in self.historical_data if e.success) / len(self.historical_data) if self.historical_data else 0,
            'website_stats': {
                website: {
                    'total': stats['total'],
                    'success_rate': stats['success'] / stats['total'] if stats['total'] > 0 else 0,
                    'avg_cost': stats['avg_cost']
                }
                for website, stats in self.website_stats.items()
            }
        }
