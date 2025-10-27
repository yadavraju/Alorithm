"""
Example client for Task Success Prediction API

Demonstrates how to use the API to predict task success.
"""
import requests
import json
from typing import Dict, Any


class TaskSuccessClient:
    """Client for interacting with Task Success Prediction API"""

    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url

    def predict(self, task_description: str, target_website: str = None, context: Dict[str, Any] = None) -> Dict:
        """
        Predict success probability for a task

        Args:
            task_description: Description of the task
            target_website: Target website domain
            context: Additional context data

        Returns:
            Prediction response dictionary
        """
        url = f"{self.base_url}/predict"
        payload = {
            "task_description": task_description,
            "target_website": target_website,
            "context": context or {}
        }

        response = requests.post(url, json=payload)
        response.raise_for_status()
        return response.json()

    def batch_predict(self, tasks: Dict[str, Dict]) -> Dict:
        """
        Predict success for multiple tasks

        Args:
            tasks: Dictionary mapping task IDs to task data

        Returns:
            Dictionary mapping task IDs to predictions
        """
        url = f"{self.base_url}/predict/batch"
        response = requests.post(url, json=tasks)
        response.raise_for_status()
        return response.json()

    def get_stats(self) -> Dict:
        """Get statistics about historical data"""
        url = f"{self.base_url}/stats"
        response = requests.get(url)
        response.raise_for_status()
        return response.json()

    def health_check(self) -> Dict:
        """Check API health"""
        url = f"{self.base_url}/health"
        response = requests.get(url)
        response.raise_for_status()
        return response.json()


def print_prediction(prediction: Dict, task_description: str):
    """Pretty print a prediction"""
    print(f"\n{'='*70}")
    print(f"Task: {task_description}")
    print(f"{'='*70}")
    print(f"✓ Success Probability: {prediction['success_probability'] * 100:.1f}%")
    print(f"✓ Confidence: {prediction['confidence'] * 100:.1f}%")
    print(f"✓ Based on {prediction['similar_tasks_count']} similar tasks")
    print(f"\n💰 Estimated Cost: {prediction['estimated_cost']}")

    if prediction['failure_points']:
        print(f"\n⚠️  Potential Failure Points:")
        for fp in prediction['failure_points']:
            print(f"   - {fp}")

    if prediction['required_capabilities']:
        print(f"\n🛠️  Required Capabilities:")
        for cap in prediction['required_capabilities'][:5]:
            print(f"   - {cap}")

    if prediction['recommendations']:
        print(f"\n💡 Recommendations:")
        for rec in prediction['recommendations']:
            print(f"   - {rec}")

    print(f"{'='*70}\n")


def main():
    """Main example demonstrating API usage"""
    client = TaskSuccessClient()

    print("🚀 Task Success Prediction API - Examples\n")

    # Example 1: Flight booking
    print("Example 1: Flight Booking")
    prediction1 = client.predict(
        task_description="Can my agent book a flight on United?",
        target_website="united.com",
        context={
            "has_account": True,
            "saved_payment": False
        }
    )
    print_prediction(prediction1, "Book flight on United")

    # Example 2: Product purchase
    print("\nExample 2: Product Purchase")
    prediction2 = client.predict(
        task_description="Buy a product on Amazon",
        target_website="amazon.com",
        context={
            "has_account": True,
            "saved_payment": True
        }
    )
    print_prediction(prediction2, "Buy product on Amazon")

    # Example 3: Form submission
    print("\nExample 3: Form Submission")
    prediction3 = client.predict(
        task_description="Submit a contact form",
        target_website="example.com"
    )
    print_prediction(prediction3, "Submit contact form")

    # Example 4: Account creation
    print("\nExample 4: Account Creation")
    prediction4 = client.predict(
        task_description="Create a new account on a social media site",
        target_website="social-media.com"
    )
    print_prediction(prediction4, "Create social media account")

    # Example 5: Batch prediction
    print("\n" + "="*70)
    print("Example 5: Batch Prediction")
    print("="*70)
    batch_tasks = {
        "task_1": {
            "task_description": "Book a flight on United",
            "target_website": "united.com"
        },
        "task_2": {
            "task_description": "Purchase a book on Amazon",
            "target_website": "amazon.com"
        },
        "task_3": {
            "task_description": "Create account on banking site",
            "target_website": "banking-site.com"
        }
    }

    batch_results = client.batch_predict(batch_tasks)
    print(f"\nProcessed {len(batch_results)} tasks:")
    for task_id, prediction in batch_results.items():
        print(f"\n{task_id}: {prediction['success_probability'] * 100:.1f}% success probability")

    # Get overall statistics
    print("\n" + "="*70)
    print("API Statistics")
    print("="*70)
    stats = client.get_stats()
    print(f"\n📊 Total Historical Tasks: {stats['total_tasks']}")
    print(f"📊 Unique Task Types: {stats['unique_task_types']}")
    print(f"📊 Unique Websites: {stats['unique_websites']}")
    print(f"📊 Overall Success Rate: {stats['overall_success_rate'] * 100:.1f}%")

    print("\n🎯 Top Websites:")
    for website, data in list(stats['website_stats'].items())[:5]:
        print(f"   {website}: {data['success_rate'] * 100:.1f}% success ({data['total']} tasks)")

    # Health check
    health = client.health_check()
    print(f"\n✅ API Status: {health['status']}")
    print(f"✅ Version: {health['version']}")


if __name__ == "__main__":
    try:
        main()
    except requests.exceptions.ConnectionError:
        print("❌ Error: Could not connect to API. Make sure the server is running:")
        print("   python app/main.py")
    except Exception as e:
        print(f"❌ Error: {e}")
