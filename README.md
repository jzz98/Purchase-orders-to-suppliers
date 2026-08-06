# Orders - módulo para Odoo 17

Módulo personalizado para administrar proveedores, productos y pedidos en Odoo. El proyecto incluye una API HTTP para consultar, crear, actualizar y eliminar pedidos, además del envío opcional de correos por SMTP.

## Requisitos

- Docker Desktop con Docker Compose v2 (`docker compose version`).
- Git, si el proyecto se obtiene desde un repositorio.
- Un puerto local libre: por defecto Odoo se publica en `http://localhost:8069`.
- Una cuenta de Gmail con una contraseña de aplicación si se desea enviar correos.

No es necesario instalar Python, PostgreSQL ni Odoo en el equipo host: los servicios se ejecutan dentro de los contenedores.

## Instalación

1. Clonar el proyecto y entrar en su carpeta:

   ```bash
   git clone <URL_DEL_REPOSITORIO>
   cd practicando_odoo
   ```

2. Crear o revisar el archivo `odoo_pg_pass` en la raíz. Debe contener únicamente la contraseña que utilizarán Odoo y PostgreSQL, sin comillas ni espacios adicionales:

   ```text
   cambia-esta-contraseña
   ```

   No publiques este archivo en el repositorio.

3. Crear el archivo `.env` para el envío de correo:

   ```env
   SMTP_USER=tu-cuenta@gmail.com
   SMTP_PASSWORD=contraseña-de-aplicacion
   SMTP_PORT=465
   ```

   `SMTP_PASSWORD` debe ser una contraseña de aplicación de Gmail, no la contraseña normal de la cuenta. El envío de correo es opcional; los pedidos se crean aunque el SMTP falle.

4. Iniciar Odoo y PostgreSQL:

   ```bash
   docker compose up -d
   ```

5. Verificar que los contenedores estén activos y revisar los logs si es necesario:

   ```bash
   docker compose ps
   docker compose logs -f web
   ```

## Configuración inicial de Odoo

1. Abrir [http://localhost:8069](http://localhost:8069).
2. Crear o seleccionar una base de datos de Odoo.
3. Activar el modo desarrollador desde **Ajustes**.
4. Ir a **Aplicaciones**, actualizar la lista de aplicaciones y buscar `Orders`.
5. Instalar el módulo.

El addon está montado en el contenedor como `/mnt/extra-addons/Orders`. Si se modifica su código, actualizar el módulo desde la interfaz o ejecutar:

```bash
docker compose exec web odoo -d <NOMBRE_DE_LA_BASE> -u Orders --stop-after-init
```

Después, reiniciar el servicio si hace falta:

```bash
docker compose restart web
```

## Uso del módulo

Al instalarlo, el módulo crea modelos para:

- Productos: nombre, precio y stock.
- Proveedores: nombre y contacto.
- Pedidos: proveedor, productos, cantidad, fecha y precio.

Los menús y vistas se encuentran en `addons/Orders/views`. Los permisos básicos están definidos en `addons/Orders/security/ir.model.access.csv`.

## API

La API utiliza autenticación de usuario de Odoo (`auth="user"`). Primero hay que iniciar sesión en Odoo y conservar la cookie de sesión.

### Iniciar sesión

```bash
curl -X POST http://localhost:8069/web/session/authenticate \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","params":{"db":"<NOMBRE_DE_LA_BASE>","login":"<USUARIO>","password":"<CONTRASEÑA>"}}' \
  -c cookies.txt
```

### Listar pedidos

```bash
curl http://localhost:8069/api/v1/orders -b cookies.txt
```

Solo se devuelven los pedidos del usuario autenticado.

### Crear un pedido

`productToOrder` debe ser una lista de IDs de productos existentes y `providerId` debe corresponder a un proveedor existente.

```bash
curl -X POST http://localhost:8069/api/v1/orders \
  -H "Content-Type: application/json" \
  -b cookies.txt \
  -d '{"providerId":1,"productToOrder":[1,2],"quantity":3,"date":"2026-08-05","price":150}'
```

Campos obligatorios: `productToOrder`, `date` y `providerId`.

### Actualizar un pedido

```bash
curl -X PUT http://localhost:8069/api/v1/orders/options \
  -H "Content-Type: application/json" \
  -b cookies.txt \
  -d '{"id":1,"quantity":5,"price":250}'
```

### Eliminar un pedido

```bash
curl -X DELETE http://localhost:8069/api/v1/orders/options \
  -H "Content-Type: application/json" \
  -b cookies.txt \
  -d '{"id":1}'
```

Respuestas exitosas y de error utilizan JSON con esta estructura general:

```json
{
  "success": true,
  "status": 201,
  "message": "Order has been created!"
}
```

## Comandos útiles

```bash
# Detener los servicios sin borrar los datos
docker compose down

# Ver logs en tiempo real
docker compose logs -f web db

# Abrir una shell dentro del contenedor de Odoo
docker compose exec web bash

# Ver los volúmenes persistentes
docker volume ls
```

Para borrar también la base de datos y los datos persistidos, usa `docker compose down -v`. Esta operación es destructiva y elimina los volúmenes de Odoo y PostgreSQL.

## Estructura del proyecto

```text
.
├── addons/Orders/       # módulo personalizado
│   ├── controllers/     # endpoints de la API
│   ├── models/          # modelos de Odoo
│   ├── security/        # permisos de acceso
│   ├── services/        # envío de correos
│   └── views/           # vistas y menús
├── compose.yml          # servicios Odoo y PostgreSQL
├── odoo_pg_pass         # secreto de PostgreSQL (privado)
└── .env                 # configuración SMTP (privada)
```

## Seguridad

- No subas `.env` ni `odoo_pg_pass` al repositorio.
- Cambia inmediatamente cualquier credencial que haya sido compartida o expuesta.
- En producción, cambia las contraseñas de ejemplo, usa HTTPS y configura correctamente los usuarios y permisos de Odoo.
- El endpoint de la API requiere una sesión autenticada y solo permite a cada usuario operar sobre sus propios pedidos.

