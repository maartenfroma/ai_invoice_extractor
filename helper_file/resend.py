import resend
from config import RESEND_API_KEY
import re

# Helper functions for sending password reset emails and validating email addresses
def send_pw_reset_email(
    email: str,
    reset_link: str
):

    resend.api_key = RESEND_API_KEY

    # Returns the result of the email sending operation data type is a 
    # dictionary containing the email sending status and details
    
    result = resend.Emails.send({
        "from": "support@fromadatasolutions.nl",
        "to": [email],
        "subject": "Wachtwoord herstellen",
        "html": f"<h1>Wachtwoord herstellen</h1><p>Klik op de volgende link om je wachtwoord te herstellen: <a href='{reset_link}'>{reset_link}</a></p>"
    })

    print(f"Password reset email sent to {email}")
    print(result)
    
    # Return the result of the email sending operation as a dictionary containing the status and details
    return result
    
def is_valid_email(email: str) -> bool:

    email_regex = (
        r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"
    )

    return re.match(
        email_regex,
        email
    ) is not None
