from abc import ABC, abstractmethod
from typing import Dict, Any

class BasePaymentProvider(ABC):
    @abstractmethod
    async def create_invoice(self, user_id: int, amount: int, description: str) -> str:
        pass

class TelegramStarsProvider(BasePaymentProvider):
    async def create_invoice(self, user_id: int, amount: int, description: str) -> str:
        # aiogram handles this, but we can have logic here
        return "invoice_url_placeholder"

class MockPaymentProvider(BasePaymentProvider):
    async def create_invoice(self, user_id: int, amount: int, description: str) -> str:
        return "mock_invoice_url"
