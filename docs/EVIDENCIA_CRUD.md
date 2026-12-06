# Evidencia CRUD de destinos

> Plantilla. Pegar la salida real de la consola en cada bloque `text`. No inventar salidas.
> Requisito previo (una vez por motor): `python -m src.create_admin` e iniciar sesión como administrador.
> Ruta en el menú: **Iniciar sesión → Gestión de destinos**.

## Cambiar de motor con `.env`

1. Copie `.env.example` a `.env` (el archivo `.env` no se sube al repositorio).
2. Para SQLite: `DB_ENGINE=sqlite` y `DB_PATH=travel_agency.db`.
3. Para MySQL: `DB_ENGINE=mysql` y complete `MYSQL_HOST`, `MYSQL_PORT`, `MYSQL_USER`, `MYSQL_PASSWORD`, `MYSQL_DATABASE`.
4. Reinicie el programa (`python -m src.main`): las tablas se crean solas al iniciar.

---

## Motor: SQLite

### Crear
Pasos: `python -m src.main` → Iniciar sesión → 1 (Gestión de destinos) → 1 (Crear destino) → ingrese nombre, país y descripción → 3 (Listar todos).
```text

```

### Listar
Pasos: 2 (Listar destinos activos) y luego 3 (Listar todos los destinos).
```text

```

### Modificar
Pasos: 4 (Modificar destino) → ID del destino → nuevos datos (vacío mantiene el actual) → 3 (Listar todos).
```text

```

### Retirar
Pasos: asigne el destino a un paquete (Gestión de paquetes → Agregar etapa) → 5 (Retirar o eliminar) → ID → `s` → 3 (Listar todos): debe aparecer "Retirado".
```text

```

### Eliminar
Pasos: cree un destino sin paquetes → 5 (Retirar o eliminar) → ID → `s` → 3 (Listar todos): ya no debe aparecer.
```text

```

### Reinicio
Pasos: 0 (Volver) → 0 (Salir) → `python -m src.main` → Iniciar sesión → 1 → 3 (Listar todos): los datos deben persistir.
```text

```

---

## Motor: MySQL

### Crear
Pasos: `python -m src.main` → Iniciar sesión → 1 (Gestión de destinos) → 1 (Crear destino) → ingrese nombre, país y descripción → 3 (Listar todos).
```text

```

### Listar
Pasos: 2 (Listar destinos activos) y luego 3 (Listar todos los destinos).
```text

```

### Modificar
Pasos: 4 (Modificar destino) → ID del destino → nuevos datos (vacío mantiene el actual) → 3 (Listar todos).
```text

```

### Retirar
Pasos: asigne el destino a un paquete (Gestión de paquetes → Agregar etapa) → 5 (Retirar o eliminar) → ID → `s` → 3 (Listar todos): debe aparecer "Retirado".
```text

```

### Eliminar
Pasos: cree un destino sin paquetes → 5 (Retirar o eliminar) → ID → `s` → 3 (Listar todos): ya no debe aparecer.
```text

```

### Reinicio
Pasos: 0 (Volver) → 0 (Salir) → `python -m src.main` → Iniciar sesión → 1 → 3 (Listar todos): los datos deben persistir.
```text

```
