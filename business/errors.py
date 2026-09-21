"""
CAPA DE NEGOCIO (Business Layer) - Errores
------------------------------------------
Las excepciones de negocio NO llevan el texto que verá el usuario, sino una
CLAVE (por ejemplo "err_price_positive") y, si hace falta, parámetros.

¿Por qué? Porque el idioma es un asunto de la capa de presentación. Así la
capa de negocio sigue sin saber nada de HTTP, plantillas ni idiomas
(Separation of Concerns), y la presentación decide en qué idioma mostrar
cada mensaje usando su diccionario de traducciones.
"""


class BusinessRuleError(Exception):
    """Se lanza cuando una operación viola una regla de negocio."""

    def __init__(self, key, **params):
        super().__init__(key)
        self.key = key          # clave del mensaje, p. ej. "err_product_not_found"
        self.params = params    # valores para el mensaje, p. ej. {"id": 7}


class ValidationError(BusinessRuleError):
    """Se lanza cuando uno o varios CAMPOS de un formulario no son válidos.

    `errors` es un diccionario {campo: clave_del_mensaje}, por ejemplo:
        {"email": "err_email", "dni": "err_dni_taken"}
    """

    def __init__(self, errors):
        super().__init__("err_validation")
        self.errors = errors
