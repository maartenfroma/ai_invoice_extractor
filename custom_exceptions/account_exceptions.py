
class AccountError(Exception):
    
     # Base class for account-related exceptions
    pass

class AccountAlreadyExistsError(AccountError):
    # Exception raised when an account with the given email already exists
    pass
    
class AccountNotFoundError(AccountError):
    # Exception raised when an account is not found
    pass

class AccountLoginError(AccountError):
    # Exception raised when login fails due to invalid credentials
    pass

class AccountRegistrationError(AccountError):
    # Exception raised when account registration fails
    pass    