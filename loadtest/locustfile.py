from locust import HttpUser, between, task


class GatewayUser(HttpUser):
    wait_time = between(0.05, 0.2)
    headers = {"X-API-Key": "dev-key"}
    messages = [
        "Привет, что продаёшь?",
        "Объясни, почему торговцы покинули город и предложи план переговоров.",
        "Привет, что продаёшь?",
    ]
    index = 0

    @task
    def chat(self):
        message = self.messages[self.index % len(self.messages)]
        self.index += 1
        with self.client.post("/v1/chat", json={"npc": "trader", "message": message},
                              headers=self.headers, name="/v1/chat", catch_response=True) as response:
            if response.status_code != 200:
                response.failure(f"HTTP {response.status_code}")
