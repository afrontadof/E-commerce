"""
CAPA DE PRESENTACIÓN (Presentation Layer) - Definición de formularios
----------------------------------------------------------------------
Describe CÓMO se dibuja el formulario de registro de clientes (tipo de <input>,
autocompletado, ejemplo). QUÉ formato es válido lo decide la capa de negocio
(business/validation_rules.py), no este archivo.
"""

# El orden de esta lista es el orden de los campos en la pantalla.
CUSTOMER_FIELDS = [
    {"name": "full_name", "type": "text", "autocomplete": "name", "placeholder": "María Quispe"},
    {"name": "email", "type": "email", "autocomplete": "email", "placeholder": "maria@ejemplo.com"},
    {"name": "phone", "type": "tel", "autocomplete": "tel", "placeholder": "+51 987654321"},
    {"name": "dni", "type": "text", "autocomplete": "off", "placeholder": "12345678"},
    {"name": "username", "type": "text", "autocomplete": "username", "placeholder": "maria_q"},
    {"name": "password", "type": "password", "autocomplete": "new-password", "placeholder": ""},
    # La confirmación no tiene regex propia: se compara con la contraseña.
    {"name": "password_confirm", "type": "password", "autocomplete": "new-password", "placeholder": ""},
    {"name": "postal_code", "type": "text", "autocomplete": "postal-code", "placeholder": "15001"},
]
