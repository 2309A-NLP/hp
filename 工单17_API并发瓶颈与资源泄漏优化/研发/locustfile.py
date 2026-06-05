from __future__ import annotations

# 工单17: Locust 压测入口

from locust import HttpUser, between, task


class RAGUser(HttpUser):
    wait_time = between(1, 2)

    @task
    def ask(self) -> None:
        self.client.post("/ask", json={"question": "locust pressure question"})
