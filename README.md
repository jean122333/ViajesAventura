# Viajes Aventura

Sistema de consola en Python para gestionar **destinos**, **paquetes turísticos** y **reservas** de una agencia de viajes.

| | |
|---|---|
| Lenguaje | Python 3 (programación orientada a objetos) |
| Base de datos | SQLite (por defecto, sin servidor) o MySQL/MariaDB (WampServer, XAMPP) |
| Seguridad | Contraseñas con `bcrypt`, documentos de pasajeros cifrados (Fernet), credenciales solo en `.env` |
| Arquitectura | En capas: `menus` → `services` → `persistence` → base de datos |

## Qué puede hacer cada usuario

| Rol | Acciones |
|---|---|
| **Administrador** | Gestionar destinos (crear, listar, modificar, eliminar o retirar) y paquetes (etapas, salidas, costos) |
| **Cliente** | Registrarse, iniciar sesión, consultar disponibilidad, reservar y ver su historial |

---

## Inicio rápido

> Requisito: Python 3.10 o superior.

**1. Instalar dependencias**

```bash
git clone https://github.com/jean122333/ViajesAventura.git
cd ViajesAventura
pip install -r requirements.txt
```

**2. Crear el archivo `.env`**

Copia `env.example` como `.env` (Windows: `copy env.example .env`).

**3. Elegir la base de datos** (edita `.env`)

| Opción | Cuándo usarla | Qué poner en `.env` |
|---|---|---|
| **SQLite** | Lo más simple, no necesita instalar nada | `DB_ENGINE=sqlite` |
| **MySQL / MariaDB** | Si usas WampServer o XAMPP | `DB_ENGINE=mysql` (ver sección más abajo) |

> `env.example` viene con `DB_ENGINE=mysql`. Si no usas MySQL, cámbialo a `sqlite`.

**4. Generar la clave de cifrado**

```bash
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

Pega el resultado en `.env`, en `DATA_KEY=`.

> Guarda esta clave. Si se pierde, los documentos de pasajeros ya guardados no se pueden recuperar. Nunca la subas a GitHub.

**5. Crear la cuenta de administrador** (una sola vez)

```bash
python -m src.create_admin
```

**6. Iniciar el programa**

```bash
python -m src.main
```

Las tablas se crean solas al iniciar. Los clientes se registran desde el menú **Registrarse**.

---

## Usar MySQL / MariaDB con WampServer o XAMPP

1. Inicia WampServer (o XAMPP) y espera a que **MariaDB/MySQL** esté en verde (puerto 3306).
2. En `.env` configura:

```env
DB_ENGINE=mysql
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=
MYSQL_DATABASE=viajes_aventura
DATA_KEY=<la clave generada>
```

3. Ejecuta el programa o `python -m src.persistence.create_db`: crea la base `viajes_aventura` y las 7 tablas.
4. Para ver los datos, abre <http://localhost/phpmyadmin> y elige `viajes_aventura`.

> En la tabla `passenger`, la columna `document` debe verse como `gAAAAA...` (cifrada), no como el RUT en texto plano.

### Datos de ejemplo y diagnóstico (opcional)

```bash
python -m src.seed_db       # inserta destinos, paquetes y reservas de demostración
python -m src.diagnostic    # revisa DATA_KEY, la conexión y cuántos registros tiene cada tabla
```

`seed_db` no duplica datos si se ejecuta varias veces. Los usuarios que crea el seed son solo de demostración y **no sirven para iniciar sesión**: usa la cuenta creada con `create_admin` o registra un cliente desde el menú.

---

## Pruebas

```bash
python -m unittest
```

## Solución de problemas

| Error | Causa y solución |
|---|---|
| `ModuleNotFoundError: pymysql` | Falta instalar dependencias: `pip install -r requirements.txt` |
| `Can't connect to MySQL server` | MariaDB/MySQL no está iniciado en Wamp/XAMPP, o el puerto de `.env` no coincide |
| `Access denied for user` | Revisa `MYSQL_USER` y `MYSQL_PASSWORD` en `.env` |
| `Falta DATA_KEY válida en .env` | Genera la clave (paso 4) y pégala en `.env` |
| `ModuleNotFoundError: src` | Ejecuta los comandos desde la carpeta raíz del proyecto, con `python -m ...` |
| Los errores inesperados del programa | Se guardan en `logs/app.log` |

## Estructura del proyecto

```
ViajesAventura/
├── src/
│   ├── domain/        Clases del negocio (Destination, Package, Booking...), sin SQL
│   ├── persistence/   Acceso a datos (DAO). Único lugar con SQL
│   ├── services/      Reglas de negocio, autenticación y permisos
│   ├── menus/         Interacción por consola
│   ├── main.py        Punto de entrada
│   ├── create_admin.py, seed_db.py, diagnostic.py
├── tests/             Pruebas automáticas
├── docs/              Documentación (seguridad, validación)
├── env.example        Plantilla de configuración
└── requirements.txt   Dependencias
```