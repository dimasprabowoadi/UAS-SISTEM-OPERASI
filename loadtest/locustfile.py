import os
import random
from locust import HttpUser, task, between

QUESTIONS = [
    "Apa syarat sidang tugas akhir?",
    "Berapa batas maksimal revisi skripsi?",
    "Bagaimana alur pendaftaran bimbingan?",
    "Kapan batas unggah draft laporan?",
]
BYPASS_CACHE = os.getenv("BYPASS_CACHE", "true").lower() == "true"

class RagUser(HttpUser):
    wait_time = between(1, 3)

    @task
    def ask_rag(self):
        url = "/ask?nocache=true" if BYPASS_CACHE else "/ask"
        payload = {"question": random.choice(QUESTIONS)}
        self.client.post(url, json=payload, name="/ask", timeout=180)
