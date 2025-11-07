"""Locust load testing configuration"""

from locust import HttpUser, between, task


class StudentsHubUser(HttpUser):
    """Simulated user for load testing"""
    
    wait_time = between(1, 5)  # Wait 1-5 seconds between tasks
    
    @task(3)
    def view_homepage(self) -> None:
        """View homepage"""
        self.client.get("/")
    
    @task(2)
    def health_check(self) -> None:
        """Check health endpoint"""
        self.client.get("/healthz")
    
    @task(1)
    def api_ping(self) -> None:
        """Ping API"""
        self.client.get("/api/v1/ping")
    
    # TODO: Add more realistic load tests once endpoints are implemented
    # @task(5)
    # def search_properties(self) -> None:
    #     """Search for properties"""
    #     self.client.get("/api/v1/search/properties?query=apartment")
    
    # @task(3)
    # def view_property(self) -> None:
    #     """View property details"""
    #     self.client.get("/api/v1/properties/1")

