class ETAError(Exception):
    def __init__(self, message: str, status_code: int = 400):
        super().__init__(message)
        self.message = message
        self.status_code = status_code


class DatosInvalidosError(ETAError):
    """Datos de entrada o de las APIs externas que no pasan la validación (422)."""

    def __init__(self, message: str):
        super().__init__(message, status_code=422)
