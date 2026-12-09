from security.password_hash import hash_password, verify_password
from models.account import Account
from datetime import datetime, timedelta
from db_management.account_db import AccountDB
from custom_exceptions.account_exceptions import AccountError, AccountLoginError, AccountNotFoundError, AccountAlreadyExistsError
import streamlit as st
import secrets


# Functie om een nieuw account te registreren met e-mail, naam, wachtwoord en optioneel bedrijfsnaam
def register_account(email:str, name:str, password:str, company_name:str="")->Account:
    
    db=None
    
    try:
        # Initializeer de databaseverbinding voor accountbeheer
        db=AccountDB()
        
      
        # Geeft het bestaande account terug als het wordt gevonden, anders None
        existing_account = db.get_by_email(email)
        
        print(f"Existing account: {existing_account}")
        
        # Als er een bestaand account wordt gevonden, genereer een fout om dubbele registratie te voorkomen
        if existing_account:
            raise AccountAlreadyExistsError("Account with this email already exists")

        
        # Hash het opgegeven wachtwoord met behulp van de hash_password functie
        password_hash = hash_password(password)
        
        now=datetime.now()
        
        account=Account(
            email=email,
            name=name,
            password_hash=password_hash,
            
            company_name=company_name,
            is_active=True,
            credit_balance=0)
        
        # Probeer het nieuw aangemaakte account op te slaan in de database
        try:
            
            print("REGISTER START")
            print("EMAIL:", email)
            db.save_account(account)    
            
            print(f"Account successfully saved: {account}")
        
        except Exception as e:
            raise AccountError(f"Error saving account: {e}")    

        # Geef het succesvol geregistreerde account terug
        
        return account
    
    except AccountAlreadyExistsError:
        raise
    
    except Exception as e:
        raise AccountError(f"Unexpected error during registration: {e}")    
    
    
    finally:
        
        if db:
            db.close()
    
# Functie om in te loggen met e-mail en wachtwoord
def login(email:str, password:str)->Account:
    
    # Initializeer de databaseverbinding voor accountbeheer
    db=None
    
    # Probeer het account op te halen en te verifiëren
    try:
        db=AccountDB()
        account=db.get_by_email(email)
        
        # Controleer of het account bestaat
        if not account:
            raise AccountNotFoundError("Account with this email does not exist")
        
        # Controleer of het opgegeven wachtwoord overeenkomt met de opgeslagen hash
        if not verify_password(password, account.password_hash):
            raise AccountLoginError("Invalid password")
        
        # Login succesvol, geef het account terug
        return account
    
    except (AccountNotFoundError, AccountLoginError):
        raise
    
    except Exception as e:
        raise AccountError(f"Unexpected error during login: {e}")
    
    finally:
        if db:
            db.close()

# Functie om uit te loggen van het huidige account
def logout()->None:
    
    # Functie om uit te loggen, kan worden uitgebreid met sessiebeheer
    try:
        
        #st.session_state.pop("logged_in", None)
        #st.session_state.pop("account", None)
        
        st.session_state.clear()
        st.rerun()

        print("Logout successful")
        
    except Exception as e:
        raise AccountError(f"Unexpected error during logout: {e}") 

# Functie om een wachtwoord reset token aan te maken voor een account
def create_password_reset_token(account_id: int, expires_in_minutes: int = 60) -> str | None:
    
    # Initializeer de databaseverbinding voor accountbeheer
    db = None
    
    # Probeer het token aan te maken en op te slaan in de database  
    try:
        db = AccountDB()
        token = secrets.token_urlsafe(32)
        expires_at = datetime.now() + timedelta(minutes=expires_in_minutes)
       
        db.save_password_reset_token(account_id, token, expires_at) 
        
        return token
    
    except Exception as e:
        print(f"Error creating password reset token: {e}")
        return None
    
    finally:
        if db:
            db.close()  