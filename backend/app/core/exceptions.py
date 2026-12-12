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