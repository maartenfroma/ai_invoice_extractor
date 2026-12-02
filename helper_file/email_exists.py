from models.account import Account
from db_management.account_db import AccountDB

def email_exists(email)->bool:
    
    # Check if an account with the given email exists in the database
    account_db = AccountDB()
    
    try:
        account = account_db.get_by_email(email)
        
        # Return True if the account exists, False otherwise
        return account is not None
    
    finally:
        account_db.close()
    
    