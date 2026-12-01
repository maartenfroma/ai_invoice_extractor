from dataclasses import dataclass
from datetime import datetime

@dataclass
class Account:
    
    email: str
    name: str
    password_hash: str
    company_name: str
    created_at: datetime
    is_active: bool
    updated_at: datetime
    
    # Met defaults
    credit_balance: int=0
    id: int | None = None