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
