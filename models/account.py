from dataclasses import dataclass, field
from datetime import datetime
from helper_file.invoice_stripe_helper import VALID_SUBSCRIPTION_STATUSES, VALID_SUBSCRIPTION_TIERS, ACCESS_GRANTING_STATUSES

# Account dataclass representing a user account with subscription details and access control
@dataclass
class Account:
    
    # Basic account information
    email: str
    name: str
    password_hash: str
    company_name: str
    is_active: bool=True
    
    # Metadata and default values
    created_at: datetime= field(default_factory=datetime.now)
    updated_at: datetime= field(default_factory=datetime.now)
    credit_balance: int=0
    id: int | None = None
    
    # Stripe subscription details
    subscription_tier: str="free"
    invoice_limit: int=10
    subscription_status: str="active"
    stripe_customer_id: str | None = None   
    stripe_subscription_id: str | None = None  
    
    # Post-initialization to validate subscription details
    def __post_init__(self):
        
        # Ensure subscription status and tier are valid
        if self.subscription_status not in VALID_SUBSCRIPTION_STATUSES:
            raise ValueError(f"Invalid subscription status: {self.subscription_status}")
        
        # Ensure subscription tier is valid
        if self.subscription_tier not in VALID_SUBSCRIPTION_TIERS:
            raise ValueError(f"Invalid subscription tier: {self.subscription_tier}")
    
    # Check if the account has access based on subscription status
    def has_access(self) -> bool:
        
        return self.subscription_status in ACCESS_GRANTING_STATUSES
    
    # Check if the account has a paid subscription
    def is_paid_subscription(self) -> bool:
        return self.subscription_tier != "free" 
    
    # Check if the account can process payments based on access and subscription tier
    def can_process_invoices(self) -> bool:
        
        # The account can process payments if it has access and is on a paid subscription tier
        return self.has_access() and self.subscription_tier != "free"