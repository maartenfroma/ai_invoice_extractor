import logging
import psycopg
from custom_exceptions.db_exceptions import InsertException
from custom_exceptions.db_exceptions import DatabaseConnectionException
from custom_exceptions.db_exceptions import UpdateException
from custom_exceptions.db_exceptions import DeleteException
from custom_exceptions.db_exceptions import TableCreationException

from psycopg.rows import dict_row

logger = logging.getLogger(__name__)

from models.invoice import Invoice

from config import DB_HOST, DB_NAME, DB_PORT, DB_USER, DB_PASSWORD
# DatabaseManager class to handle database operations such as 
# creating tables and managing connections

# Returns a DatabaseManager instance with an active database connection
# This class provides the following methods:

# - create_invoice_table: Creates the invoices table if it doesn't exist "returns
# - insert_invoice: Inserts a new invoice into the invoices table
# - get_all_invoices: Retrieves all invoices from the invoices table
# - get_invoices_by_supplier: Retrieves invoices from the invoices table by supplier
# - get_dashboard_stats: Retrieves dashboard statistics from the invoices table
# - get_supplier_totals: Retrieves the total amounts for each supplier from the invoices table
# - get_invoices_by_status: Retrieves an invoice from the invoices table by its invoice number
# - update_invoice_status: Updates the booking status of an invoice by its invoice number

class DatabaseManager:
    
    def __init__(self):
        
        # Initialize the database connection
        try:
            self.conn = psycopg.connect(host=DB_HOST,
                                        port=DB_PORT,
                                        dbname=DB_NAME,
                                        user=DB_USER,
                                        password=DB_PASSWORD)
        except Exception as e:
            logger.error(f"Niet gelukt om verbinding te maken met de database: {e}")
            
            raise DatabaseConnectionException(f"Niet gelukt om verbinding te maken met de database: {e}") from e
      
    def create_invoice_table(self):
            
            # Create the invoices table if it doesn't exist and insert the provided invoice data
            
            try:
                
                query="""
                    CREATE TABLE IF NOT EXISTS invoices (
                        id SERIAL PRIMARY KEY,
                        account_id INTEGER REFERENCES accounts(id), 
                        
                        supplier TEXT,
                        supplier_vat_number TEXT,
                        supplier_chamber_of_commerce TEXT,
                        
                        invoice_number TEXT UNIQUE,
                        invoice_date DATE,
                        due_date DATE,
                        
                        currency VARCHAR(10) DEFAULT 'EUR',
                        exchange_rate NUMERIC(12,6) DEFAULT 1.0,
                        
                        
                        total_ex_vat NUMERIC(12,2),
                        vat_amount NUMERIC(12,2),
                        vat_amount_eur NUMERIC(12,2),
                        
                        total_inc_vat NUMERIC(12,2),
                        total_inc_vat_eur NUMERIC(12,2),
                        
                        category TEXT,
                        ledger_account TEXT,
                        
                        confidence NUMERIC,
                        
                        booking_status TEXT DEFAULT 'NEW',
                        source_file TEXT,
                        
                        created_at TIMESTAMP DEFAULT NOW()
                    )
                """
                
                # Execute the query to create the invoices table if 
                # it doesn't exist
                
                with self.conn.cursor() as cursor:
                    cursor.execute(query)
                    
                # Commit the transaction to save the changes
                self.conn.commit()  
                
                
            except Exception as e:
                
                logger.error(f"Niet gelukt om de factuur tabel aan te maken: {e}")
                
                # Rollback the transaction in case of an error
                self.conn.rollback()
                raise TableCreationException(f"Niet gelukt om de factuur tabel aan te maken: {e}") from e
                
     
     
    # Method to insert a new invoice into the invoices table
    def insert_invoice(self, invoice: Invoice):
        try:
            
            query = """
                INSERT INTO invoices (account_id, supplier, supplier_vat_number, supplier_chamber_of_commerce, invoice_number, 
                invoice_date, due_date, currency, exchange_rate, total_ex_vat, vat_amount, vat_amount_eur, total_inc_vat, total_inc_vat_eur, category, ledger_account, booking_status, source_file, confidence)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            with self.conn.cursor() as cursor:
                
                # Execute the query to insert the new invoice into 
                # the invoices table
                cursor.execute(query, (
                    invoice.account_id,
                    invoice.supplier,
                    invoice.supplier_vat_number,
                    invoice.supplier_chamber_of_commerce,
                    invoice.invoice_number,
                    invoice.invoice_date,
                    invoice.due_date,
                    invoice.currency,
                    invoice.exchange_rate,
                    invoice.total_ex_vat,
                    invoice.vat_amount,
                    invoice.vat_amount_eur,
                    invoice.total_inc_vat,
                    invoice.total_inc_vat_eur,
                    invoice.category,
                    invoice.ledger_account,
                    invoice.booking_status,
                    invoice.source_file,
                    invoice.confidence
                ))
            
            # Commit the transaction to save the changes
            self.conn.commit()
            
        except Exception as e:
            logger.error(f"Niet gelukt om de factuur in te voegen: {e}")
            
            # Rollback the transaction in case of an error
            self.conn.rollback()
            raise InsertException(f"Niet gelukt om de factuur in te voegen: {e}") from e
        
    # Method to check if an invoice exists in the invoices table based on account_id, 
    # supplier, and invoice_number
    # Returns True if the invoice exists, False otherwise
    def invoice_exists(self,  account_id: int, supplier: str, invoice_number: str) -> bool:
        try:
            query = """
                SELECT 1
                FROM invoices
                WHERE account_id = %s
                AND supplier = %s
                AND invoice_number = %s
                LIMIT 1
            """

            with self.conn.cursor() as cursor:
                cursor.execute(query, (account_id, supplier, invoice_number))
                
                
                result = cursor.fetchone()

            return result is not None

        except Exception as e:
            logger.error(f"Niet gelukt om te controleren of de factuur bestaat: {e}")
            raise RuntimeError(f"Niet gelukt om te controleren of de factuur bestaat: {e}") from e
        
        
    # Method to retrieve all invoices from the invoices table   
    def get_all_invoices(self):
        
        try:
            query = """
                SELECT
                    *
                FROM invoices
                ORDER BY invoice_date DESC
            """

            with self.conn.cursor(row_factory=dict_row) as cursor:
                cursor.execute(query)

                # Fetch all invoice rows from the query result
                rows = cursor.fetchall()

                # Fetch the column headers from the cursor description for the DataFrame columns
                headers = list(rows[0].keys()) if rows else []
                
                
            # Return the fetched rows and headers for the DataFrame columns
            # DataType is Tuple[List[Tuple], List[str]] where the first element is 
            # the list of invoice rows and the second element is the list of column headers    
            return rows, headers

        except Exception as e:
            logger.error(f"Niet gelukt om de facturen op te halen: {e}")
            raise RuntimeError(f"Niet gelukt om de facturen op te halen: {e}") from e
        
    
    def get_invoices_by_account(self, account_id: int):
        
        try:
            query = """
                SELECT *
                FROM invoices
                WHERE account_id = %s
                ORDER BY invoice_date DESC
            """

            with self.conn.cursor(row_factory=dict_row) as cursor:
                cursor.execute(query, (account_id,))
                rows = cursor.fetchall()

            # Return the list of invoices for the given account
            return rows

        except Exception as e:
            logger.error(f"Niet gelukt om de facturen op te halen voor account: {e}")
            raise 
        
    def get_invoices_by_supplier(self, supplier: str, account_id: int):
        
        try:
            query = """
                SELECT *
                FROM invoices
                WHERE supplier = %s AND account_id = %s
                ORDER BY invoice_date DESC
            """

            with self.conn.cursor(row_factory=dict_row) as cursor:
                cursor.execute(query, (supplier, account_id))
                rows = cursor.fetchall()

            # Return the invoice row if found, None otherwise
            return rows

        except Exception as e:
            logger.error(f"Niet gelukt om de facturen op te halen voor leverancier: {e}")
            raise RuntimeError(f"Niet gelukt om de facturen op te halen voor leverancier: {e}") from e
        
        
    def get_dashboard_stats(self, account_id: int):
        try:
            query = """
                SELECT
                    COUNT(*) AS invoice_count,
                    COALESCE(SUM(total_inc_vat_eur), 0) AS total_inc_vat,
                    COUNT(DISTINCT supplier) AS supplier_count,
                    COALESCE(SUM(vat_amount_eur), 0) AS vat_total
                    
                FROM invoices
                WHERE account_id = %s
            """

            with self.conn.cursor() as cursor:
                
                cursor.execute(query, (account_id,))
                row = cursor.fetchone()

            # Map the row values to a dictionary for easier access
            return {
                    "invoice_count": row[0],
                    "total_inc_vat": row[1],
                    "supplier_count": row[2],
                    "vat_total": row[3]
                }

        except Exception as e:
            logger.error(f"Niet gelukt om de dashboard statistieken op te halen: {e}")
            raise RuntimeError(f"Niet gelukt om de dashboard statistieken op te halen: {e}") from e
        
    
    # Get the total invoice amount per supplier
    def get_supplier_totals(self, account_id: int):
        try:
            query = """
                SELECT
                    supplier,
                    COALESCE(SUM(total_inc_vat_eur), 0) AS total_inc_vat
                FROM invoices
                WHERE account_id = %s
              GROUP BY supplier
              ORDER BY total_inc_vat DESC
            """

            with self.conn.cursor(row_factory=dict_row) as cursor:
                cursor.execute(query, (account_id,))
                rows = cursor.fetchall()

            # Return the list of suppliers with their total invoice amounts
            return rows

        except Exception as e:
            logger.error(f"Niet gelukt om de totalen per leverancier op te halen: {e}")
            raise RuntimeError(f"Niet gelukt om de totalen per leverancier op te halen: {e}") from e    
        
    
    def get_invoices_by_status(self, status: str, account_id: int):
        try:
            query = """
                SELECT *
                FROM invoices
                WHERE booking_status = %s AND account_id = %s
                ORDER BY invoice_date DESC
            """

            with self.conn.cursor(row_factory=dict_row) as cursor:
                cursor.execute(query, (status, account_id))
                
                rows = cursor.fetchall()

            # Return the invoice row if found, None otherwise
            return rows

        except Exception as e:
            logger.error(f"Niet gelukt om de facturen op te halen op status: {e}")
            raise RuntimeError(f"Niet gelukt om de facturen op te halen op status: {e}") from e
        
    def update_invoice_status(self, invoice_number: str, new_status: str, account_id: int):
        try:
            query = """
                UPDATE invoices
                SET booking_status = %s
                WHERE invoice_number = %s AND account_id = %s
            """

            with self.conn.cursor() as cursor:
                cursor.execute(query, (new_status, invoice_number, account_id))
                self.conn.commit()

        except Exception as e:
            logger.error(f"Niet gelukt om de status van de factuur bij te werken: {e}")
            raise RuntimeError(f"Niet gelukt om de status van de factuur bij te werken: {e}") from e
        
    
    def delete_invoices(self, invoice_id):
        try:
            query = """
            DELETE FROM invoices
            WHERE id = ANY(%s)
            """

            with self.conn.cursor() as cursor:
                cursor.execute(query, (invoice_id,)) if isinstance(invoice_id, list) else cursor.execute(query, ([invoice_id],))

                self.conn.commit()

        except Exception as e:
            logger.error(f"Niet gelukt om de factuur te verwijderen: {e}")
            raise DeleteException(f"Niet gelukt om de factuur te verwijderen: {e}") from e
