from dataclasses import dataclass
from datetime import datetime

@dataclass
class Account:
    id: int | None = None
    email: str
    name: str
    password_hash: str
    company_name: str
    created_at: datetime
    is_active: bool
    updated_at: datetime
    credit_balance: int=10