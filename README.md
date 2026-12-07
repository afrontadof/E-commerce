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
E-commerce/
├── app.py                          # Punto de entrada, ensambla las 3 capas
├── requirements.txt
├── presentation/                   # CAPA DE PRESENTACIÓN
│   ├── routes.py                   # Controladores (vistas HTML + API REST)
│   ├── i18n.py                     # Internacionalización: idioma activo y función t()
│   ├── auth.py                     # Decorador @jwt_required (lee el Bearer token)
│   ├── forms.py                    # Cómo se dibuja el formulario de clientes
│   ├── translations/               # Textos por idioma: es.json, en.json, pt.json
│   ├── static/
│   │   ├── css/register.css
│   │   └── js/                     # i18n.js, register.js (regex), exchange.js (fetch) y fx-worker.js (Web Worker)
│   └── templates/
│       ├── base.html               # Cabecera con menú desplegable de idioma
│       ├── index.html, form.html   # Productos
│       └── customers.html, register.html   # Clientes (formulario con regex)
├── business/                       # CAPA DE NEGOCIO
│   ├── product_service.py          # Reglas de negocio de productos
│   ├── customer_service.py         # Reglas de negocio de clientes
│   ├── auth_service.py             # Login y emisión/validación de tokens JWT
│   ├── validation_rules.py         # Expresiones regulares de cada campo
│   └── errors.py                   # Errores con CLAVE de mensaje (sin idioma)
├── data/                           # CAPA DE DATOS
│   ├── database.py                 # Conexión SQLite + creación de tablas
│   ├── models.py                   # Entidades Product y Customer
│   ├── product_repository.py       # CRUD de productos (patrón Repository)
│   └── customer_repository.py      # Alta y consultas de clientes
├── scripts/create_demo_user.py     # Crea el cliente demo para probar el login
└── tests/
    ├── test_customer_validation.py # Pruebas de los regex y del CustomerService
    └── test_auth.py                # Pruebas del login y del Bearer token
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
- Lista de clientes (`/customers`)
- Registro de cliente con validación por regex (`/customers/new`)
- Cambio de idioma (`/language?lang=es|en|pt`), desde el menú desplegable de la cabecera
- API REST en JSON (protegida con **JWT**, ver sección *Autenticación*):
  - `POST /api/auth/login` (público: devuelve el token)
  - `GET /api/auth/me` 🔒
  - `GET /api/products` 🔒
  - `GET /api/products/<id>` 🔒
  - `POST /api/products` 🔒

## Validaciones de negocio implementadas

- El nombre del producto es obligatorio.
- El precio debe ser numérico y mayor que 0.
- El stock debe ser un entero y no puede ser negativo.

Estas reglas viven **únicamente** en `business/product_service.py`, para
que cualquier consumidor (UI web o API) las reutilice sin duplicar código.

## Internacionalización (menú desplegable de idioma)

La interfaz está disponible en **español, inglés y portugués**. El menú desplegable
está en la cabecera de todas las páginas.

- **Dónde vive:** en la capa de **presentación** (`presentation/i18n.py` y
  `presentation/translations/*.json`), porque el idioma es un asunto de la interfaz.
- **Cómo se elige el idioma:** lo que el usuario seleccione en el menú (se guarda en la
  sesión) > el idioma del navegador (`Accept-Language`) > español.
- **En las plantillas** se usa `{{ t("clave") }}`; en Python, `translate("clave", parametro=valor)`.
- **Mensajes de la capa de negocio:** `BusinessRuleError` ya no lleva texto en español, sino
  una **clave** (`"err_price_positive"`). La presentación la traduce. Así la capa de negocio
  sigue sin saber nada de idiomas ni de HTTP. La API JSON también responde traducida
  e incluye el campo `code` con la clave.
- Si el usuario cambia de idioma con un formulario a medias, lo que ya escribió se conserva
  (excepto las contraseñas, que nunca se guardan).
- Los datos guardados en la base de datos (nombres y descripciones de productos) no se
  traducen: se muestran tal como fueron escritos.

### Agregar otro idioma

1. Copia `presentation/translations/es.json` como `fr.json` y traduce los valores (no las claves).
2. Añade `"fr": "Français"` al diccionario `LANGUAGES` de `presentation/i18n.py`.

## Registro de clientes: validación con expresiones regulares

El formulario `/customers/new` valida cada campo con una **regex**. Los patrones se definen
**una sola vez**, en la capa de negocio (`business/validation_rules.py`), y se usan en dos sitios:

1. **Servidor (Python):** `CustomerService` comprueba cada campo con `re.fullmatch`. Es la
   validación que protege al sistema, y se aplica siempre (aunque el navegador no ejecute JavaScript).
2. **Navegador (JavaScript):** Flask entrega los mismos patrones a `register.js`, que avisa
   mientras el usuario escribe. Al lado del formulario, el panel **"Patrones en uso"** muestra el
   regex real de cada campo y si el valor actual coincide.

| Campo | Patrón | Idea clave |
|---|---|---|
| Nombre completo | `^(?=.{2,60}$)[A-Za-zÀ-ÖØ-öø-ÿ]+(?:[ '\-][A-Za-zÀ-ÖØ-öø-ÿ]+)*$` | Lookahead para el largo; letras acentuadas |
| Correo | `^[A-Za-z0-9._%+\-]+@[A-Za-z0-9\-]+(?:\.[A-Za-z0-9\-]+)*\.[A-Za-z]{2,}$` | Grupos no capturantes y cuantificadores |
| Teléfono | `^(?:\+\d{1,3}[ \-]?)?\d{9}$` | Prefijo opcional con `?` |
| DNI | `^\d{8}$` | Cuantificador exacto |
| Usuario | `^[A-Za-z][A-Za-z0-9_]{3,15}$` | Primer carácter distinto del resto |
| Contraseña | `^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[^\w\s]).{8,64}$` | Varios lookaheads = varias condiciones a la vez |
| Código postal (opcional) | `^\d{5}$` | Campo opcional: vacío es válido |

Además de los regex, el servicio aplica reglas de negocio que no son de formato: la confirmación
de contraseña debe coincidir, y el correo, el DNI y el usuario no pueden repetirse (sin
distinguir mayúsculas). La contraseña se guarda **hasheada** (`werkzeug.security`), nunca en texto plano.

Los patrones usan solo sintaxis que entienden a la vez `re` de Python y `RegExp` de JavaScript.

## Autenticación con JWT (login + Bearer token)

La API REST exige un **JSON Web Token** en todos los endpoints de productos. El flujo es:

```
1. POST /api/auth/login  {usuario, contraseña}  ->  access_token (JWT firmado, caduca en 30 min)
2. Cada petición protegida envía:  Authorization: Bearer <access_token>
3. Sin token / token inválido / token expirado  ->  401 Unauthorized
```

**Respeta las capas:** `business/auth_service.py` decide si las credenciales y el token son válidos
(no conoce Flask ni HTTP); `presentation/auth.py` solo lee la cabecera `Authorization` y responde 401.
Los clientes y sus contraseñas hasheadas son los que ya existían (tabla `customers`).

| Endpoint | Acceso | Descripción |
|---|---|---|
| `POST /api/auth/login` | público | Body `{"username": "...", "password": "..."}` (en `username` también vale el correo). 200 con el token, 400 si faltan datos, 401 si las credenciales son incorrectas |
| `GET /api/auth/me` | 🔒 Bearer | Datos del cliente dueño del token |
| `GET /api/products`, `GET /api/products/<id>`, `POST /api/products` | 🔒 Bearer | Ahora requieren token |

Las pantallas web (`/`, `/customers`, formularios) no cambian.

**Token:** algoritmo HS256; claims `sub` (id), `username`, `iat`, `exp`. Se rechazan tokens sin `exp`,
firmados con otra clave, con algoritmo `none` o expirados. Un login fallido devuelve siempre el mismo
mensaje, exista o no el usuario.

**Configuración (variables de entorno):**

| Variable | Por defecto | Uso |
|---|---|---|
| `JWT_SECRET_KEY` | clave de desarrollo (avisa con un warning) | Clave para firmar tokens. **Obligatorio definirla en producción** |
| `JWT_EXPIRES_MINUTES` | `30` | Vida del token |

**Probarlo con curl:**

```bash
python -m scripts.create_demo_user          # crea demo_user / Demo#2024 (o registra uno en /customers/new)
python app.py

# 1) Sin token -> 401
curl -i http://127.0.0.1:5000/api/products

# 2) Login -> devuelve access_token
curl -X POST http://127.0.0.1:5000/api/auth/login \
     -H "Content-Type: application/json" \
     -d '{"username":"demo_user","password":"Demo#2024"}'

# 3) Usar el token
curl http://127.0.0.1:5000/api/products -H "Authorization: Bearer <access_token>"
```

Las claves de error (`err_invalid_credentials`, `err_token_missing`, `err_token_invalid`,
`err_token_expired`, `err_credentials_required`) están traducidas a es/en/pt y se devuelven también en el campo `code`.

## Pruebas

```bash
python -m unittest discover -v
```

Las pruebas verifican cada regex con valores válidos e inválidos, el `CustomerService` con un
repositorio falso en memoria (posible gracias a la inyección de dependencias) y la autenticación JWT
(`tests/test_auth.py`: login, token inválido/expirado/sin `exp`/`alg=none`, y el flujo completo contra
la API con una base de datos temporal).

## Diagrama de componentes

![Diagrama de componentes](docs/diagrama_componentes.png)

Fuente editable: `docs/diagrama_componentes.svg`.

## Consumo de un servicio externo desde el front end

La pantalla de productos (`/`) muestra una columna **"Precio convertido"**. El navegador
llama directamente (con `fetch`) a la API pública de tipo de cambio
`https://open.er-api.com/v6/latest/PEN` (gratuita, sin API key, con CORS habilitado) y
convierte los precios en soles a **USD, EUR o BRL** según la moneda elegida.

- **Código:** `presentation/static/js/exchange.js` (capa de presentación; Flask no participa en la llamada).
- **Caché:** la respuesta se guarda 1 hora en `sessionStorage` para no repetir la consulta.
- **Robustez:** tiene tiempo límite de 8 s; si el servicio falla o no hay internet, la tabla sigue
  mostrando los precios en soles y aparece un aviso traducido.
- **Idiomas:** los textos (`fx_*`) están en `es.json`, `en.json` y `pt.json`; el formato de moneda usa `Intl.NumberFormat`.
- **Requisito:** el navegador necesita conexión a internet.

### Web Worker: conversión de precios en un hilo aparte

La conversión y el formato de los precios **no se calculan en el hilo principal** de la página,
sino en un **Web Worker** (`presentation/static/js/fx-worker.js`).

- **Flujo:** `exchange.js` obtiene las tasas con `fetch` (llamada asíncrona) y le envía al worker
  `{ id, rate, currency, lang, prices }` con `postMessage`. El worker convierte cada precio, lo formatea
  con `Intl.NumberFormat` y responde `{ id, values }`. `exchange.js` solo escribe el resultado en la tabla.
- **Por qué un worker:** un worker corre en otro hilo, así que la conversión no bloquea la interfaz aunque
  la lista de productos sea muy grande. No puede tocar el DOM ni `sessionStorage`: por eso la caché y el
  pintado siguen en `exchange.js`, y el worker solo recibe y devuelve datos.
- **`id` de petición:** si el usuario cambia de moneda rápido, se descartan las respuestas viejas del worker.
- **Robustez:** si el worker falla, se muestra el mismo aviso de error de siempre y la tabla conserva los
  precios en soles.
- **Cómo verlo:** al convertir, aparece la etiqueta verde *"Precios calculados en un Web Worker"* (solo si el
  worker respondió). En las herramientas de desarrollo del navegador, `fx-worker.js` aparece en
  *Sources → Threads* (Chrome) o en *Debugger → Workers* (Firefox).
