"""
CAPA DE NEGOCIO - Notificación de eventos
-----------------------------------------
Define QUÉ hechos de negocio se publican ("producto creado", "actualizado",
"eliminado") pero NO CÓMO se entregan. La entrega (WebSockets) la implementa la
capa de presentación y se inyecta en el servicio, igual que el repositorio.
Así la capa de negocio sigue sin conocer Flask ni Socket.IO.
"""

PRODUCT_CREATED = "product_created"
PRODUCT_UPDATED = "product_updated"
PRODUCT_DELETED = "product_deleted"


class NullNotifier:
    """Notificador por defecto: no hace nada (útil en pruebas o sin tiempo real)."""

    def publish(self, event, payload):
        pass
