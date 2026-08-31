# Catálogo de Productos — Arquitectura Web N-Capas

Aplicación web sencilla (CRUD de productos, estilo e-commerce) construida
siguiendo el patrón de **Arquitectura en Capas (N-Layer / Layered Architecture)**
descrito en el artículo de referencia:

> Ozkaya, M. (2021). *Layered (N-Layer) Architecture*.
> https://medium.com/design-microservices-architecture-with-patterns/layered-n-layer-architecture-e15ffdb7fa42

## Stack utilizado

- **Lenguaje:** Python 3
- **Framework web:** Flask
- **Base de datos:** SQLite (archivo local, sin necesidad de instalar un servidor)

## Correspondencia con la arquitectura del artículo

| Capa del artículo         | Carpeta          | Responsabilidad                                                                 |
|----------------------------|------------------|-----------------------------------------------------------------------------------|
| **Presentation tier** (UI) | `presentation/`  | Rutas Flask (controladores), plantillas HTML, entrada/salida HTTP y una API REST |
| **Business tier**          | `business/`      | Reglas de negocio y validaciones (`ProductService`)                              |
| **Data tier**               | `data/`          | Acceso a datos: modelo `Product`, `ProductRepository` (patrón Repository) y conexión SQLite |

Cada capa **solo conoce a la capa inmediatamente inferior**:

```
Presentación  ──depende de──>  Negocio  ──depende de──>  Datos
   (Flask)                  (ProductService)         (ProductRepository)
```

- La capa de **Presentación** nunca ejecuta SQL directamente ni contiene reglas de negocio.
- La capa de **Negocio** no sabe qué framework HTTP se usa, ni qué motor de base de datos hay debajo: recibe el repositorio "inyectado" (Dependency Inversion Principle).
- La capa de **Datos** solo sabe traducir operaciones a SQL; no valida reglas de negocio (por ejemplo, "precio > 0").

Esto aplica los principios mencionados en el artículo:
- **SoC (Separation of Concerns):** cada capa tiene una única responsabilidad.
- **SOLID** (especialmente *Single Responsibility* y *Dependency Inversion*): el `ProductService` recibe el repositorio por constructor en lugar de crearlo él mismo, por lo que se podría sustituir SQLite por otra base de datos sin tocar la capa de negocio.

## Estructura del proyecto

```
n-layer-app/
├── app.py                     # Punto de entrada, ensambla las 3 capas
├── requirements.txt
├── presentation/               # CAPA DE PRESENTACIÓN
│   ├── routes.py               # Controladores (vistas HTML + API REST)
│   └── templates/
│       ├── base.html
│       ├── index.html
│       └── form.html
├── business/                   # CAPA DE NEGOCIO
│   └── product_service.py      # Reglas de negocio y validaciones
└── data/                       # CAPA DE DATOS
    ├── database.py             # Conexión SQLite + creación de tablas
    ├── models.py                # Entidad Product
    └── product_repository.py   # Operaciones CRUD (patrón Repository)
```

## Cómo ejecutar

1. Instalar dependencias:
   ```bash
   pip install -r requirements.txt
   ```

2. Ejecutar la aplicación:
   ```bash
   python app.py
   ```

3. Abrir el navegador en:
   ```
   http://127.0.0.1:5000
   ```

La base de datos SQLite (`data/store.db`) se crea automáticamente la
primera vez que se ejecuta la app, junto con 3 productos de ejemplo.

## Funcionalidad

- Listar productos (`/`)
- Crear producto (`/products/new`)
- Editar producto (`/products/<id>/edit`)
- Eliminar producto (`/products/<id>/delete`)
- API REST en JSON:
  - `GET /api/products`
  - `GET /api/products/<id>`
  - `POST /api/products`

## Validaciones de negocio implementadas

- El nombre del producto es obligatorio.
- El precio debe ser numérico y mayor que 0.
- El stock debe ser un entero y no puede ser negativo.

Estas reglas viven **únicamente** en `business/product_service.py`, para
que cualquier consumidor (UI web o API) las reutilice sin duplicar código.
