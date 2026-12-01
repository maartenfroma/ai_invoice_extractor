from dataclasses import dataclass, field
from datetime import datetime

@dataclass
class Account:
    
    email: str
    name: str
    password_hash: str
    company_name: str
    is_active: bool=True
    
    # Met defaults
    created_at: datetime= field(default_factory=datetime.now)
    updated_at: datetime= field(default_factory=datetime.now)
    credit_balance: int=0
    id: int | None = None