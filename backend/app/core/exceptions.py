class AuthenticationError(Exception):

    def __init__(
        self,
        message: str = "Invalid credentials or session"
    ):

        self.message = message

        super().__init__(message)


class AuthorizationError(Exception):

    def __init__(
        self,
        message: str = "Permission denied"
    ):

        self.message = message

        super().__init__(message)

class ResourceNotFoundError(Exception):

    def __init__(
        self,
        message: str = "Resource not found"
    ):

        self.message = message

        super().__init__(message)        

class BusinessValidationError(Exception):
    def __init__(self, message: str):
        self.message = message
        super().__init__(message)

class ConflictError(Exception):
    def __init__(self, message: str):
        self.message = message
        super().__init__(message)        