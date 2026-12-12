class ServiceError(Exception):
    def __init__(self, code: str, message: str, status: int) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.status = status


class InvalidData(ServiceError):
    def __init__(
        self, message: str = "Usa retornos decimales finitos en todas las filas válidas."
    ) -> None:
        super().__init__("invalid_numeric_data", message, 422)


def invalid_parameters() -> ServiceError:
    return ServiceError(
        "invalid_parameters", "Envía un archivo y dos parámetros numéricos válidos.", 400
    )


def invalid_csv() -> ServiceError:
    return ServiceError(
        "invalid_csv", "Revisa el encabezado, las fechas y las columnas del CSV.", 422
    )


def unsupported_format() -> ServiceError:
    return ServiceError(
        "unsupported_format", "Envía un CSV UTF-8 mediante multipart/form-data.", 415
    )


def resource_limit(status: int) -> ServiceError:
    return ServiceError(
        "resource_limit_exceeded", "Reduce el tamaño de la solicitud o inténtalo más tarde.", status
    )


def infeasible() -> ServiceError:
    return ServiceError(
        "infeasible_constraints", "Aumenta el peso máximo o el límite de volatilidad.", 422
    )


def optimization_failed() -> ServiceError:
    return ServiceError("optimization_failed", "No fue posible verificar la optimización.", 500)
