"""
Locust Load Test Suite for Aetherius v2.3 API Endpoints.

Run commands:
  Basic (50 users):
    locust -f tests/locustfile.py --headless -u 50 -r 5 -t 60s --host=http://127.0.0.1:5000
  
  With HTML report:
    locust -f tests/locustfile.py --headless -u 50 -r 5 -t 60s --host=http://127.0.0.1:5000 --html=locust_report.html
  
  Web UI mode:
    locust -f tests/locustfile.py --host=http://127.0.0.1:5000
    Then open http://localhost:8089

Metrics tracked:
  - RPS (Requests Per Second)
  - Latency: avg, median, 95th percentile, max
  - Error rate per endpoint
"""

from locust import HttpUser, task, between, events
import json
import time
import logging

logger = logging.getLogger(__name__)


class AetheriusAPIUser(HttpUser):
    """Simulate 50 concurrent users hitting Aetherius API endpoints."""
    
    wait_time = between(0.5, 2.0)
    
    def on_start(self):
        """Initialize user session with login if available."""
        self.session_token = None
        try:
            response = self.client.post("/api/auth/login", json={
                "username": "test_user",
                "password": "test_pass"
            }, catch_response=True)
            if response.status_code == 200:
                data = response.json()
                self.session_token = data.get("token")
                response.success()
            else:
                response.success()
        except Exception:
            pass
    
    def get_headers(self):
        """Get request headers with optional auth token."""
        headers = {"Content-Type": "application/json"}
        if self.session_token:
            headers["Authorization"] = f"Bearer {self.session_token}"
        return headers
    
    @task(5)
    def chat_endpoint(self):
        """Test /api/chat - Main chat endpoint (highest weight)."""
        test_messages = [
            "Hello, what is 2+2?",
            "Explain quantum computing briefly.",
            "Write a haiku about programming.",
            "What's the weather like?",
            "Help me with a Python function."
        ]
        message = test_messages[int(time.time()) % len(test_messages)]
        
        with self.client.post(
            "/api/chat",
            json={"message": message, "context": []},
            headers=self.get_headers(),
            catch_response=True,
            name="/api/chat"
        ) as response:
            if response.status_code in [200, 401]:
                response.success()
            else:
                response.failure(f"Status {response.status_code}: {response.text[:100]}")
    
    @task(3)
    def shell_execute(self):
        """Test /api/shell/execute - Shell command execution."""
        safe_commands = [
            "echo 'Hello World'",
            "pwd",
            "date",
            "whoami",
            "ls -la"
        ]
        cmd = safe_commands[int(time.time()) % len(safe_commands)]
        
        with self.client.post(
            "/api/shell/execute",
            json={"command": cmd},
            headers=self.get_headers(),
            catch_response=True,
            name="/api/shell/execute"
        ) as response:
            if response.status_code in [200, 401, 403]:
                response.success()
            else:
                response.failure(f"Status {response.status_code}")
    
    @task(2)
    def workflow_run(self):
        """Test /api/workflow/run - Workflow execution."""
        with self.client.post(
            "/api/settings/workflow/run",
            json={
                "chain_name": "research",
                "input_data": {"query": "test benchmark query"}
            },
            headers=self.get_headers(),
            catch_response=True,
            name="/api/workflow/run"
        ) as response:
            if response.status_code in [200, 401, 404]:
                response.success()
            else:
                response.failure(f"Status {response.status_code}")
    
    @task(2)
    def get_tasks(self):
        """Test /api/tasks - Task listing."""
        with self.client.get(
            "/api/tasks",
            headers=self.get_headers(),
            catch_response=True,
            name="/api/tasks"
        ) as response:
            if response.status_code in [200, 401]:
                response.success()
            else:
                response.failure(f"Status {response.status_code}")
    
    @task(1)
    def get_settings(self):
        """Test /api/settings - Settings endpoint."""
        with self.client.get(
            "/api/settings",
            headers=self.get_headers(),
            catch_response=True,
            name="/api/settings"
        ) as response:
            if response.status_code in [200, 401]:
                response.success()
            else:
                response.failure(f"Status {response.status_code}")
    
    @task(1)
    def health_check(self):
        """Test /api/health - Health check endpoint."""
        with self.client.get(
            "/api/health",
            catch_response=True,
            name="/api/health"
        ) as response:
            if response.status_code == 200:
                response.success()
            else:
                response.failure(f"Health check failed: {response.status_code}")
    
    @task(1)
    def auth_status(self):
        """Test /api/auth/status - Auth status check."""
        with self.client.get(
            "/api/auth/status",
            headers=self.get_headers(),
            catch_response=True,
            name="/api/auth/status"
        ) as response:
            if response.status_code == 200:
                response.success()
            else:
                response.failure(f"Status {response.status_code}")


class AetheriusHeavyUser(HttpUser):
    """Simulate heavy API users for stress testing."""
    
    wait_time = between(0.1, 0.5)
    weight = 1
    
    @task(10)
    def rapid_chat(self):
        """Rapid fire chat requests for stress testing."""
        with self.client.post(
            "/api/chat",
            json={"message": "Quick test", "context": []},
            catch_response=True,
            name="/api/chat [heavy]"
        ) as response:
            if response.status_code in [200, 401, 429]:
                response.success()
            else:
                response.failure(f"Status {response.status_code}")


@events.test_stop.add_listener
def on_test_stop(environment, **kwargs):
    """Log summary statistics when test stops."""
    stats = environment.stats
    
    print("\n" + "=" * 60)
    print("AETHERIUS v2.3 LOAD TEST SUMMARY")
    print("=" * 60)
    
    total_requests = stats.total.num_requests
    total_failures = stats.total.num_failures
    error_rate = (total_failures / total_requests * 100) if total_requests > 0 else 0
    
    print(f"Total Requests: {total_requests}")
    print(f"Total Failures: {total_failures}")
    print(f"Error Rate: {error_rate:.2f}%")
    print(f"RPS: {stats.total.total_rps:.2f}")
    print(f"Avg Latency: {stats.total.avg_response_time:.2f}ms")
    print(f"95th Percentile: {stats.total.get_response_time_percentile(0.95):.2f}ms")
    print(f"Max Latency: {stats.total.max_response_time:.2f}ms")
    print("=" * 60)
    
    print("\nPer-Endpoint Stats:")
    for name, stat in sorted(stats.entries.items()):
        entry = stat
        print(f"  {name[1]}: {entry.num_requests} reqs, "
              f"{entry.avg_response_time:.1f}ms avg, "
              f"{entry.get_response_time_percentile(0.95):.1f}ms 95th")
    print("=" * 60 + "\n")
