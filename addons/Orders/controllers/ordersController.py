from odoo import http
from odoo.http import request
from odoo.exceptions import AccessDenied
from ..services.emailManager import send_email


class OrdersController(http.Controller):
    """Endpoints HTTP para consultar y administrar pedidos."""

    def _response(self, success, status, message, data=None):
        # Centraliza el formato de todas las respuestas JSON de la API.
        payload = {
            "success": success,
            "status": status,
            "message": message,
        }
        if data is not None:
            payload["data"] = data

        return request.make_json_response(payload, status=status)

    def _get_provider_contact(self, create_order_data, env):
        # Obtiene el proveedor asociado al pedido y devuelve solo su correo.
        provider_id = create_order_data.get("providerId")
        if not provider_id:
            return None

        # Un dominio Odoo siempre se expresa como una lista de tuplas.
        provider = env["provider.provider"].sudo().search(
            [("id", "=", provider_id)],
            limit=1,
        )
        return provider.contact or None

    # GET lista pedidos y POST crea un pedido.
    @http.route('/api/v1/orders', type="http", auth="user", methods=["GET", "POST"], csrf=False)
    def createOrder(self, **kwargs):
        """Lista pedidos con GET o crea un pedido nuevo con POST."""
        try:
            data = request.get_json_data() or {}
            env = request.env
            user = env.user

            if request.method == "GET":
                # Solo se devuelven pedidos pertenecientes al usuario actual.
                get_orders = env["orders.orders"].sudo().search([
                    ("userId", "=", user.id)
                ])
                read_data = get_orders.read([
                    "productToOrder",
                    "quantity",
                    "date",
                    "price",
                ])
                return self._response(True, 200, "Data", read_data)

            # Comprueba los campos mínimos antes de acceder a ellos.
            required_fields = ("productToOrder", "date", "providerId")
            missing_fields = [field for field in required_fields if not data.get(field)]
            if missing_fields:
                return self._response(
                    False,
                    400,
                    "Missing fields: " + ", ".join(missing_fields),
                )

            # El campo Many2many debe recibirse como una lista de IDs.
            product_ids = data["productToOrder"]
            if not isinstance(product_ids, list) or not all(
                isinstance(product_id, int) for product_id in product_ids
            ):
                return self._response(False, 400, "productToOrder must be a list of IDs")

            # Comprueba si ya existe un pedido con el mismo producto y fecha.
            verify_order = env["orders.orders"].sudo().search([
                ("productToOrder", "in", product_ids),
                ("date", "=", data["date"]),
                ("userId", "=", user.id),
            ], limit=1)
            if verify_order:
                return self._response(False, 409, "This order already exists")

            # El ORM de Odoo espera el comando (6, 0, ids) para un Many2many.
            # Ignora campos desconocidos enviados por el cliente.
            allowed_fields = {"providerId", "productToOrder", "quantity", "date", "price"}
            order_values = {
                field: value for field, value in data.items()
                if field in allowed_fields
            }
            order_values["productToOrder"] = [(6, 0, product_ids)]
            order_values["userId"] = user.id
            env["orders.orders"].sudo().create(order_values)

            # Solo intenta enviar correo si el proveedor tiene contacto.
            provider_contact = self._get_provider_contact(data, env)
            if provider_contact:
                try:
                    send_email(to=provider_contact)
                except Exception as email_error:
                    # El pedido ya fue creado; un fallo SMTP no debe convertir
                    # una operación exitosa en un error HTTP 500.
                    print(email_error)

            return self._response(True, 201, "Order has been created!")
        except AccessDenied:
            return self._response(False, 401, "Not auth")
        except Exception as exp:
            # La respuesta debe ser un objeto HTTP, no una tupla.
            print(exp)
            return self._response(False, 500, "Something went wrong")

    # PUT actualiza y DELETE elimina un pedido.
    @http.route("/api/v1/orders/options", methods=["PUT", "DELETE"], auth="user", type="http", csrf=False)
    def ordersOptions(self, **kwargs):
        """Actualiza un pedido con PUT o lo elimina con DELETE."""
        try:
            data = request.get_json_data() or {}
            env = request.env
            user = env.user

            if not data.get("id"):
                return self._response(False, 400, "Missing field: id")

            # Solo permite operar sobre pedidos del usuario actual.
            order = env["orders.orders"].sudo().search([
                ("id", "=", data["id"]),
                ("userId", "=", user.id),
            ], limit=1)
            if not order:
                return self._response(False, 404, "Order doesn't exist")

            if request.method == "PUT":
                # No se permite modificar el ID ni el propietario.
                allowed_fields = {"providerId", "productToOrder", "quantity", "date", "price"}
                update_values = {
                    field: value for field, value in data.items()
                    if field in allowed_fields
                }

                # Convierte una lista de productos al formato Many2many de Odoo.
                if "productToOrder" in update_values:
                    product_ids = update_values["productToOrder"]
                    if not isinstance(product_ids, list) or not all(
                        isinstance(product_id, int) for product_id in product_ids
                    ):
                        return self._response(False, 400, "productToOrder must be a list of IDs")
                    update_values["productToOrder"] = [(6, 0, product_ids)]

                order.write(update_values)
                return self._response(True, 200, "Data already updated")

            # El método ORM correcto para eliminar registros es `unlink()`.
            order.unlink()
            return self._response(True, 200, "Data has been deleted")
        except AccessDenied:
            return self._response(False, 401, "Not auth")
        except Exception as exp:
            print(exp)
            return self._response(False, 500, "Something went wrong")
