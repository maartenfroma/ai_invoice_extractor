from datetime import datetime
from unittest import result

import psycopg
from config import DB_HOST, DB_NAME, DB_PORT, DB_USER, DB_PASSWORD
from models.account import Account

from psycopg.rows import dict_row
import logging

logging.basicConfig(level=logging.INFO)




# AccountDB class for managing account-related database operations using psycopg and PostgreSQL
class AccountDB:
    
    def __init__(self):
        
        # Initialize the database connection using psycopg and the configuration parameters
        self.conn=psycopg.connect(
            host=DB_HOST,
            dbname=DB_NAME,
            port=DB_PORT,
            user=DB_USER,
            password=DB_PASSWORD
        )
        
    
    # Create the accounts table in the database if it doesn't exist
    def create_table_account(self):
        
        try:
            cursor=self.conn.cursor()
            cursor.execute("""
                      
           CREATE TABLE IF NOT EXISTS accounts (
               
               id SERIAL PRIMARY KEY,
               email TEXT UNIQUE NOT NULL,
               name TEXT NOT NULL,
               password_hash TEXT NOT NULL,
               company_name TEXT,
               is_active BOOLEAN DEFAULT TRUE,
               created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
               updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
               credit_balance INTEGER DEFAULT 10,
               subscription_tier VARCHAR(20) DEFAULT 'free',
               invoice_limit INTEGER DEFAULT 5,
               subscription_status VARCHAR(20) DEFAULT 'active',
               stripe_customer_id VARCHAR(255),
               stripe_subscription_id VARCHAR(255)
           )
       """)
       
            self.conn.commit()
      
        except Exception as e:
            print(f"Error creating accounts table: {e}")
            
        finally:
            cursor.close()
    
    def create_table_pw_reset(self):

        try:
            cursor = self.conn.cursor()

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS password_reset_tokens (
                    id SERIAL PRIMARY KEY,
                    account_id INTEGER NOT NULL,
                    token VARCHAR(255) NOT NULL UNIQUE,
                    expires_at TIMESTAMP NOT NULL,
                    used BOOLEAN DEFAULT FALSE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

                    CONSTRAINT fk_password_reset_account
                    FOREIGN KEY (account_id)
                    REFERENCES accounts(id)
                    ON DELETE CASCADE
                )
            """)

            self.conn.commit()

        except Exception as e:
            print(
                f"Error creating password_reset_tokens table: {e}"
            )

        finally:
            cursor.close()
  
    
    # Save an account to the database
    def save_account(self, account:Account):
        
        try:
            cursor = self.conn.cursor()
            
            print(f"Saving account: {account.email}")
            
            
            # Implement the logic to save the account to the database
            cursor.execute("""
                INSERT INTO accounts (email, name, password_hash, company_name, created_at, is_active, updated_at, credit_balance, subscription_tier, invoice_limit, subscription_status, stripe_customer_id, stripe_subscription_id)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                RETURNING id
            """, (account.email, account.name, account.password_hash, 
                  account.company_name, account.created_at, account.is_active, account.updated_at, account.credit_balance,
                  account.subscription_tier, account.invoice_limit, account.subscription_status, account.stripe_customer_id, account.stripe_subscription_id))
            
            # Fetch the returned ID and set it to the account object
            account.id = cursor.fetchone()[0]
                        
            print(f"Account ID: {account.id}")
            print(f"Account successfully saved: {account}")
            
            # Commit the transaction to save the account in the database
            self.conn.commit()
            
            
        except Exception as e:
            self.conn.rollback()  # Rollback the transaction in case of an error
            raise
        
        # Close the connection cursor in the finally block
        finally:
            cursor.close()
            
    
    # Delete an account from the database by ID
    def delete_account(self, id):
        
        # Implement the logic to delete the account from the database
        try:
            cursor = self.conn.cursor()
            cursor.execute("DELETE FROM accounts WHERE id = %s", (id,))
            self.conn.commit()
            
        except Exception as e:
            
            self.conn.rollback()  # Rollback the transaction in case of an error
            print(f"Error deleting account: {e}")
            raise
        
        finally:
            cursor.close()
            
    
    
    # Get an account object from the database by email
    def get_by_email(self, email):
        
        # Implement the logic to get the account by email from the database
        try:
            cursor = self.conn.cursor()
            
            cursor.execute("SELECT * FROM accounts WHERE email = %s", (email,))
            account = cursor.fetchone()
            
            # Return the fetched account object (or None if not found)
            if account:
                
                print(f"Fetched account by email: {account}")
                
                return Account(
                                id=account[0],
                                email=account[1],
                                name=account[2],
                                password_hash=account[3],
                                company_name=account[4],
                                is_active=account[5],
                                created_at=account[6],
                                updated_at=account[7],
                                credit_balance=account[8],
                                subscription_tier=account[9],
                                invoice_limit=account[10],
                                subscription_status=account[11],
                                stripe_customer_id=account[12],
                                stripe_subscription_id=account[13]
                            )
            return None
          
        
        except Exception as e:
            self.conn.rollback()  # Rollback the transaction in case of an error
            raise
        
        finally:
            cursor.close()
        
    
    # Get an account object from the database by ID
    def get_by_id(self, id):
        
        # Implement the logic to get the account by ID from the database
        try:
            cursor = self.conn.cursor()
            cursor.execute("SELECT * FROM accounts WHERE id = %s", (id,))
            account = cursor.fetchone()
            
            # Return the fetched account object (or None if not found)
            if account:
               return Account(
                                id=account[0],
                                email=account[1],
                                name=account[2],
                                password_hash=account[3],
                                company_name=account[4],
                                is_active=account[5],
                                created_at=account[6],
                                updated_at=account[7],
                                credit_balance=account[8],
                                subscription_tier=account[9],
                                invoice_limit=account[10],
                                subscription_status=account[11],
                                stripe_customer_id=account[12],
                                stripe_subscription_id=account[13]
                            )
            return None
            
            
        
        except Exception as e:
            self.conn.rollback()  # Rollback the transaction in case of an error
            raise
        finally:
            cursor.close()
           
    
    # Update an account object in the database by ID
    def update_account(self, id, account):
        
        # Implement the logic to update the account in the database
        try:
            cursor = self.conn.cursor()
            cursor.execute("""
                UPDATE accounts
                SET email = %s, name = %s, password_hash = %s, company_name = %s, created_at = %s, updated_at = %s, is_active = %s, credit_balance = %s,
                subscription_tier = %s, invoice_limit = %s, subscription_status = %s, stripe_customer_id = %s, stripe_subscription_id = %s
                WHERE id = %s
            """, (account.email, account.name, account.password_hash, account.company_name, account.created_at, account.updated_at, account.is_active, account.credit_balance,
                  account.subscription_tier, account.invoice_limit, account.subscription_status, account.stripe_customer_id, account.stripe_subscription_id, id))
            
            
            
            self.conn.commit()
            
        except Exception as e:
            self.conn.rollback()  # Rollback the transaction in case of an error
            raise
        finally:
            cursor.close()
          
    def update_password(self, id, new_password_hash)->None:
        try:
            cursor = self.conn.cursor()
            cursor.execute("""
                UPDATE accounts
                SET password_hash = %s, updated_at = %s
                WHERE id = %s
            """, (new_password_hash, datetime.now(), id))
            self.conn.commit()
            
        except Exception as e:
            self.conn.rollback()  # Rollback the transaction in case of an error
            raise
            
        finally:
            cursor.close()
            
    def save_password_reset_token(self, account_id:int, token:str, expires_at):
        try:
            cursor = self.conn.cursor()
            cursor.execute("""
                INSERT INTO password_reset_tokens (account_id, token, expires_at)
                VALUES (%s, %s, %s)
            """, (account_id, token, expires_at))
            self.conn.commit()
        except Exception as e:
            self.conn.rollback()  # Rollback the transaction in case of an error
            logging.error(f"Error saving password reset token: {e}")
            raise
        finally:
            cursor.close()  
      
    # Retrieve a password reset token from the database by token value  
    def get_password_reset_token(self, token:str):
        
        cursor = None
        
        # Initialize the result variable to None
        try:
            # Create a cursor for executing the SQL query
            cursor = self.conn.cursor(row_factory=dict_row)
            cursor.execute("""
                SELECT *
                FROM password_reset_tokens
                WHERE token = %s
                LIMIT 1
            """, (token,))
            
        
            # Fetch the first row from the result set, if any   
            result=cursor.fetchone()
            
            logging.info(f"Password reset token retrieved: {result}")
            
            # Return the retrieved password reset token, or None if not found
            return result
        
        except Exception as e:
            self.conn.rollback()  # Rollback the transaction in case of an error
            logging.error(f"Error retrieving password reset token: {e}")
            raise
            
        
        finally:
            cursor.close() 
            
            
    def mark_password_reset_token_as_used(self, token:str)->None:
        try:
            cursor = self.conn.cursor()
            
            cursor.execute(
            """
            UPDATE password_reset_tokens
            SET used = TRUE
            WHERE token = %s
            """,
            (token,)
                   )
            
            self.conn.commit()
            
        except Exception as e:
            self.conn.rollback()  # Rollback the transaction in case of an error
            logging.error(f"Error marking password reset token as used: {e}")
            raise
        finally:
            cursor.close()  
            
            
    def delete_expired_reset_tokens(self):

        try:
            cursor = self.conn.cursor()

            cursor.execute(
                """
                DELETE FROM password_reset_tokens
                WHERE expires_at < CURRENT_TIMESTAMP
                """
            )

            self.conn.commit()
            
        except Exception as e:
            self.conn.rollback()  # Rollback the transaction in case of an error
            logging.error(f"Error deleting expired password reset tokens: {e}")
            
            raise

        finally:
            cursor.close()
           
    # Get the number of invoices associated with a specific account
    def get_invoice_count_by_account(self, account_id: int) -> int:

        cursor = None

        try:
            cursor = self.conn.cursor()

            cursor.execute(
                """
                SELECT COUNT(*)
                FROM invoices
                WHERE account_id = %s
                """,
                (account_id,)
            )

            result = cursor.fetchone()
            # Return the count of invoices for the given account ID 
            return result[0]
        
        except Exception as e:
            logging.error(f"Error getting invoice count for account {account_id}: {e}")
            raise

        finally:
            if cursor:
                cursor.close()
                
                
    def get_monthly_invoice_count_by_account(self, account_id: int) -> int:

        query = """
            SELECT COUNT(*)
            FROM invoices
            WHERE account_id = %s
            AND DATE_TRUNC('month', created_at)
                = DATE_TRUNC('month', CURRENT_DATE)
        """

        try:
            cursor = self.conn.cursor()
            cursor.execute(query, (account_id,))
            result = cursor.fetchone()
            cursor.close()

            return result[0] if result else 0
        except Exception as e:
            logging.error(f"Error getting monthly invoice count for account {account_id}: {e}")
            raise
      
    # Update the subscription details for an account identified by email
    def update_subscription_by_email(
        self,
        email: str,
        subscription_tier: str,
        invoice_limit: int,
        subscription_status: str,
        stripe_customer_id: str | None = None,
        stripe_subscription_id: str | None = None,
    ) -> bool:
        
        logging.info(f"Updating subscription for account with email: {email}")
        cursor = None
        try:
            cursor = self.conn.cursor()
            cursor.execute(
                """
                UPDATE accounts
                SET subscription_tier = %s,
                    invoice_limit = %s,
                    subscription_status = %s,
                    stripe_customer_id = COALESCE(%s, stripe_customer_id),
                    stripe_subscription_id = COALESCE(%s, stripe_subscription_id),
                    updated_at = CURRENT_TIMESTAMP
                WHERE LOWER(email) = LOWER(%s)
                """,
                (
                    subscription_tier,
                    invoice_limit,
                    subscription_status,
                    stripe_customer_id,
                    stripe_subscription_id,
                    email.strip(),
                ),
            )
            updated = cursor.rowcount > 0
            self.conn.commit()
            if not updated:
                logging.warning(f"No account found for Stripe email: {email}")
                
            return updated
        
        except Exception as e:
            self.conn.rollback()
            logging.error(f"Error updating subscription for {email}: {e}")
            raise
        
        finally:
            if cursor:
                cursor.close()
                
    # Update the subscription details for an account identified by Stripe subscription ID
    def update_subscription_by_stripe_id(
        self,
        stripe_subscription_id: str,
        subscription_tier: str,
        invoice_limit: int,
        subscription_status: str,
        stripe_customer_id: str | None = None,
    ) -> bool:
        logging.info(f"Updating subscription for account with Stripe subscription ID: {stripe_subscription_id}")
        cursor = None
        try:
            cursor = self.conn.cursor()
            cursor.execute(
                """
                UPDATE accounts
                SET subscription_tier = %s,
                    invoice_limit = %s,
                    subscription_status = %s,
                    stripe_customer_id = COALESCE(%s, stripe_customer_id),
                    updated_at = CURRENT_TIMESTAMP
                WHERE stripe_subscription_id = %s
                   OR (%s IS NOT NULL AND stripe_customer_id = %s)
                """,
                (
                    subscription_tier,
                    invoice_limit,
                    subscription_status,
                    stripe_customer_id,
                    stripe_subscription_id,
                    stripe_customer_id,
                    stripe_customer_id,
                ),
            )
            updated = cursor.rowcount > 0
            self.conn.commit()
            if not updated:
                logging.warning(
                    f"No account found for Stripe subscription: {stripe_subscription_id}"
                )
            return updated
        except Exception as e:
            self.conn.rollback()
            logging.error(
                f"Error updating subscription for Stripe ID {stripe_subscription_id}: {e}"
            )
            raise
        finally:
            if cursor:
                cursor.close()
                
    # Close the database connection
    def close(self):
        
        try:
            self.conn.close()
            
        except Exception as e:
            print(f"Error closing the connection: {e}")
    
   
    