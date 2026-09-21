"""
CAPA DE NEGOCIO (Business Layer) - Reglas de validación con REGEX
------------------------------------------------------------------
Aquí se define, una sola vez, qué formato debe tener cada dato de un cliente.

Estas mismas expresiones regulares se usan en dos sitios:
    1. En el servidor (Python, módulo `re`), dentro de CustomerService.
       Es la validación que realmente protege al sistema.
    2. En el navegador (JavaScript, `RegExp`), para avisar al usuario mientras
       escribe. La capa de presentación se las entrega a la plantilla.

Por eso los patrones usan solo sintaxis compatible con ambos lenguajes
(sin \\p{L}, sin grupos con nombre, etc.).
"""

import re

# Letras con tilde, ñ, ç... (rango Latin-1) para nombres en español, inglés y portugués
_LETRAS = "A-Za-zÀ-ÖØ-öø-ÿ"

# El orden de este diccionario es el orden en que se muestran los campos.
# "error" es la clave del mensaje que la capa de presentación traducirá.
CUSTOMER_RULES = {
    "full_name": {
        # Palabras formadas por letras, separadas por espacio, apóstrofo o guion.
        # El lookahead (?=.{2,60}$) limita el largo total a 2-60 caracteres.
        "pattern": rf"^(?=.{{2,60}}$)[{_LETRAS}]+(?:[ '\-][{_LETRAS}]+)*$",
        "error": "err_full_name",
        "required": True,
    },
    "email": {
        "pattern": r"^[A-Za-z0-9._%+\-]+@[A-Za-z0-9\-]+(?:\.[A-Za-z0-9\-]+)*\.[A-Za-z]{2,}$",
        "error": "err_email",
        "required": True,
    },
    "phone": {
        # Prefijo internacional opcional (+51) seguido de 9 dígitos.
        "pattern": r"^(?:\+\d{1,3}[ \-]?)?\d{9}$",
        "error": "err_phone",
        "required": True,
    },
    "dni": {
        "pattern": r"^\d{8}$",
        "error": "err_dni",
        "required": True,
    },
    "username": {
        # Empieza con letra; luego letras, números o guion bajo. 4 a 16 en total.
        "pattern": r"^[A-Za-z][A-Za-z0-9_]{3,15}$",
        "error": "err_username",
        "required": True,
    },
    "password": {
        # Varios lookaheads = varias condiciones a la vez: minúscula, mayúscula,
        # dígito y símbolo. Largo total de 8 a 64 caracteres.
        "pattern": r"^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[^\w\s]).{8,64}$",
        "error": "err_password",
        "required": True,
    },
    "postal_code": {
        # Código postal peruano: 5 dígitos. Es opcional.
        "pattern": r"^\d{5}$",
        "error": "err_postal_code",
        "required": False,
    },
}

# Campos cuyo valor NO se recorta con strip(): los espacios de una contraseña cuentan.
_NO_STRIP = {"password", "password_confirm"}


def clean(name, value):
    """Normaliza el valor recibido: None -> "" y quita espacios sobrantes."""
    value = value or ""
    return value if name in _NO_STRIP else value.strip()


def check_field(name, value):
    """Comprueba un campo contra su regex.

    Devuelve None si es válido, o la clave del mensaje de error.
    """
    rule = CUSTOMER_RULES[name]
    value = clean(name, value)
    if not value:
        return "err_required" if rule["required"] else None
    return None if re.fullmatch(rule["pattern"], value) else rule["error"]
