from password_hash import hash_password, verify_password
from models.account import Account
from datetime import datetime
from db_management.account_db import AccountDB
from custom_exceptions.account_exceptions import AccountError, AccountNotFoundError, AccountAlreadyExistsError


# Functie om een nieuw account te registreren met e-mail, naam, wachtwoord en optioneel bedrijfsnaam
def register_account(email:str, name:str, password:str, company_name:str="")->Account:
    
    try:
        # Initializeer de databaseverbinding voor accountbeheer
        db=AccountDB()
        
        # Controleer of er al een account bestaat met het opgegeven e-mailadres
        try:
            # Geeft het bestaande account terug als het wordt gevonden, anders None
            existing_account = db.get_account_by_email(email)
            print(f"Bestaand account gevonden: {existing_account}")
            
            # Als er een bestaand account wordt gevonden, genereer een fout om dubbele registratie te voorkomen
            if existing_account:
                raise AccountAlreadyExistsError("Account met dit e-mailadres bestaat al")
            
        except Exception as e:
            
            print(f"Fout bij het controleren van bestaand account: {e}")
            
            return None
        
        # Hash het opgegeven wachtwoord met behulp van de hash_password functie
        password_hash = hash_password(password)
        
        account=Account(
            email=email,
            name=name,
            password_hash=password_hash,
            
            company_name=company_name,
            created_at=datetime.now(),
            updated_at=datetime.now(),
            is_active=True,
            credit_balance=0)
        
        # Probeer het nieuw aangemaakte account op te slaan in de database
        try:
            db.save_account(account)    
        
        except Exception as e:
            print(f"Fout bij het opslaan van account: {e}")
            return None

        # Geef het succesvol geregistreerde account terug
        
        return account
    
    
    except Exception as e:
        print(f"Onverwachte fout tijdens registratie: {e}")
        return None
    
    finally:
        db.close()
    