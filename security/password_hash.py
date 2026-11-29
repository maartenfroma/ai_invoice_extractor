import bcrypt

# Hash a password using bcrypt and return the hashed password as a string
def hash_password(password: str) -> str:
    
    # Generate a salt and hash the password using bcrypt
    salt = bcrypt.gensalt()
    
    # Hash the password with the generated salt using bcrypt
    hashed_password = bcrypt.hashpw(password.encode('utf-8'), salt)
    
    # Return the hashed password as a UTF-8 decoded string
    return hashed_password.decode('utf-8')  

# Verify a password against a hashed password using bcrypt
def verify_password(password: str, hashed_password: str) -> bool:
    
    # Verify the provided password against the hashed password using bcrypt
    return bcrypt.checkpw(password.encode('utf-8'), hashed_password.encode('utf-8'))