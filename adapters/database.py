import os
from typing import Any
import psycopg


class DatabaseConnection:
    _instance = None
    database_url: str

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.database_url = os.getenv(
                "DATABASE_URL",
                "postgresql://postgres:postgres@localhost:5432/shipping_db",
            )
        return cls._instance

    def get_connection(self) -> psycopg.Connection[Any]:
        return psycopg.connect(self.database_url)