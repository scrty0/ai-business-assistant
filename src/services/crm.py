from abc import ABC, abstractmethod
from typing import Optional, Dict, Any

class BaseCRM(ABC):
    @abstractmethod
    async def create_lead(self, name: str, phone: str, details: str) -> str:
        pass

    @abstractmethod
    async def get_lead_status(self, lead_id: str) -> str:
        pass

class MockCRM(BaseCRM):
    async def create_lead(self, name: str, phone: str, details: str) -> str:
        import uuid
        lead_id = str(uuid.uuid4())
        print(f"[MockCRM] Created lead {lead_id} for {name}")
        return lead_id

    async def get_lead_status(self, lead_id: str) -> str:
        return "New"

class AmoCRM(BaseCRM):
    # Implementation placeholder
    async def create_lead(self, name: str, phone: str, details: str) -> str:
        # would use httpx to call AmoCRM API
        return "amo_12345"

    async def get_lead_status(self, lead_id: str) -> str:
        return "Active"
