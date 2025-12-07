"""
Locust stress test for Aetherius API endpoints.
Run with: locust -f tests/locustfile.py --headless -u 100 -r 10 -t 30s --host=http://127.0.0.1:5000
"""

from locust import HttpUser, task, between
import json


class AetheriusUser(HttpUser):
    """Simulate users interacting with Aetherius."""
    
    wait_time = between(0.1, 0.5)
    
    @task(3)
    def chat_endpoint(self):
        """Test chat endpoint - highest priority."""
        self.client.post("/api/chat", json={
            "message": "Hello, what is 2+2?",
            "context": []
        }, catch_response=True)
    
    @task(2)
    def get_projects(self):
        """Test projects listing."""
        self.client.get("/api/projects", catch_response=True)
    
    @task(1)
    def get_settings(self):
        """Test settings endpoint."""
        self.client.get("/api/settings", catch_response=True)
    
    @task(1)
    def health_check(self):
        """Test health endpoint."""
        with self.client.get("/api/health", catch_response=True) as response:
            if response.status_code == 200:
                response.success()
            else:
                response.failure(f"Got {response.status_code}")
    
    @task(1)
    def upload_test(self):
        """Test file upload endpoint."""
        self.client.post("/api/upload", 
            files={"file": ("test.txt", b"test content", "text/plain")},
            catch_response=True)
