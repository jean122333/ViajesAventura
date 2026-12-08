# Viajes Aventura

Sistema de consola en Python para gestionar destinos, paquetes turísticos y reservas de una agencia de viajes.
Arquitectura en capas (`domain`, `persistence`, `services`, `menus`), con persistencia en SQLite o MySQL
y acceso seguro con contraseñas cifradas (bcrypt) y credenciales solo en `.env`.

## Instalación

```bash
git clone https://github.com/jean122333/ViajesAventura.git
cd ViajesAventura
pip install -r requirements.txt
cp env.example .env
```

Editar `.env` según el motor (`DB_ENGINE=sqlite` o `mysql`).

Generar la clave que cifra el documento de los pasajeros y pegarla en `DATA_KEY` dentro de `.env`:

```bash
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

Recordatorio: Si se pierde la clave, los documentos ya guardados no se pueden recuperar.

## Base de datos, Seed y Diagnóstico

Si usas DB_ENGINE=mysql, inicia primero el servicio *MySQL* en *WampServer* o *XAMPP* (puerto 3306) antes de correr los comandos.

Desde la raíz del proyecto, ejecuta en orden:

bash
python -m src.seed_db      # crea la base de datos/tablas e inserta datos iniciales cifrando documentos
python -m src.diagnostic   # verifica DATA_KEY, la conexión al motor y el conteo de las 7 tablas


- seed_db: invoca a create_db() para crear automáticamente el esquema (user, destination, travel_package, package_stage, package_departure, booking, passenger) si no existe y carga registros de prueba de forma idempotente (no duplica datos si se ejecuta más de una vez).
- diagnostic: valida que DATA_KEY tenga formato Fernet válido ([OK]), comprueba la conexión al motor configurado ([OK]) y muestra cuántos registros tiene cada tabla.

### Verificar las tablas en WampServer / XAMPP

1. Asegúrate de que los servicios *Apache* y *MySQL* estén iniciados en WampServer o XAMPP.
2. Abre tu navegador e ingresa a http://localhost/phpmyadmin.
3. Selecciona la base de datos viajes_aventura en el panel izquierdo para ver las 7 tablas creadas.
4. Abre la tabla passenger (pestaña *Examinar*): en la columna document verás cadenas cifradas que comienzan con gAAAAA... en lugar del RUT en texto plano, confirmando que el cifrado con DATA_KEY funciona correctamente.

## Ejecución

Desde la raíz del proyecto:

```bash
python -m src.create_admin   # una sola vez: crea la cuenta de administrador (pide los datos por pantalla)
python -m src.main           # inicia el programa
```

Los clientes se registran desde el menú "Registrarse"; el administrador gestiona destinos y paquetes.

## Pruebas

```bash
python -m unittest
```

## Estructura

- `src/domain`: clases del negocio (sin SQL).
- `src/persistence`: acceso a datos (único lugar con SQL).
- `src/services`: reglas de negocio.
- `src/menus`: interacción por consola.
- `tests/`, `docs/`, `sql/`.
