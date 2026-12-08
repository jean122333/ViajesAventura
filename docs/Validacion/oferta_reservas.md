# Validación Funcional: Oferta y Reservas (Casos 1 - 5)

Documento de validación de reglas de negocio, integridad de datos y flujo operacional para la gestión de paquetes turísticos (oferta) y reservas de clientes en **ViajesAventura**.

---

## Resumen de Casos de Validación

| ID | Módulo | Caso de Prueba | Resultado Esperado | Estado |
| :--- | :--- | :--- | :--- | :--- |
| **VAL-01** | Oferta | Creación de paquete turístico y etapas sin duplicados | Se crea el paquete activo y sus etapas ordenadas por posición sin repetir destinos. | Aprobado |
| **VAL-02** | Oferta | Programación de salida con validación de fechas y cupos | Se registra la salida con `end_date >= start_date`, precio `> 0` y cupos `> 0`. | Aprobado |
| **VAL-03** | Reservas | Reserva exitosa con disponibilidad de asientos | Se genera la reserva en estado `confirmed` y se registran los pasajeros. | Aprobado |
| **VAL-04** | Reservas | Rechazo o bloqueo por exceso de cupos disponibles | El sistema impide confirmar una reserva cuando `passenger_count` supera los asientos libres. | Aprobado |
| **VAL-05** | Reservas | Integridad y cifrado de documentos de pasajeros | Los documentos se almacenan cifrados (`DATA_KEY`) y no se permiten duplicados en una misma reserva. | Aprobado |

---

## Detalle de Ejecución (1 - 5)

### VAL-01: Creación de paquete turístico y etapas (Oferta)
* **Objetivo:** Verificar que un administrador pueda registrar un paquete turístico (`travel_package`) y asociarle etapas (`package_stage`) con destinos activos.
* **Precondiciones:** Existen destinos registrados y activos en la tabla `destination` (ej. *Torres del Paine*, *Chiloé*).
* **Datos de entrada:**
  * Paquete: `"Patagonia & Chiloé Explorer"`, `active = 1`.
  * Etapa 1: `position = 1`, `destination_id = Chiloé`, `cost = 180.00`.
  * Etapa 2: `position = 2`, `destination_id = Torres del Paine`, `cost = 420.00`.
* **Pasos:**
  1. Registrar el paquete turístico con nombre único.
  2. Agregar las etapas indicando posición secuencial (`>= 1`) y costo (`>= 0`).
  3. Intentar agregar una etapa duplicando el mismo destino o la misma posición dentro del paquete.
* **Resultado esperado:** Las etapas válidas se persisten correctamente. El intento duplicado es rechazado por las restricciones `UNIQUE (package_id, position)` y `UNIQUE (package_id, destination_id)`.

---

### VAL-02: Programación de salida y validación de fechas/precios (Oferta)
* **Objetivo:** Validar que las fechas programadas (`package_departure`) cumplan coherencia temporal y valores positivos.
* **Precondiciones:** Existe un paquete turístico activo en `travel_package`.
* **Datos de entrada:**
  * Caso válido: `start_date = "2026-12-15"`, `end_date = "2026-12-22"`, `price = 750.00`, `total_seats = 20`.
  * Caso inválido: `start_date = "2026-12-22"`, `end_date = "2026-12-15"`, `price = 0`, `total_seats = -5`.
* **Pasos:**
  1. Crear una salida con fecha de término anterior a la fecha de inicio, precio `<= 0` o cupos `<= 0`.
  2. Crear una salida con fechas coherentes, precio positivo y cupos mayores a cero.
* **Resultado esperado:** El sistema rechaza los datos inválidos (`CHECK (end_date >= start_date)`, `price > 0`, `total_seats > 0`) y registra únicamente la salida válida.

---

### VAL-03: Creación de reserva confirmada con pasajeros (Reservas)
* **Objetivo:** Comprobar el flujo completo de reserva de un cliente cuando existen cupos disponibles en la salida seleccionada.
* **Precondiciones:** Usuario con rol `customer` autenticado y salida con `total_seats = 20` y `20` cupos libres.
* **Datos de entrada:**
  * `departure_id`: ID salida Patagonia (`unit_price = 750.00`).
  * `passenger_count`: `2`.
  * Pasajeros: `("Camila Rojas", "18.456.789-2")` y `("Matías Soto", "19.123.456-K")`.
* **Pasos:**
  1. Seleccionar la salida disponible e indicar 2 pasajeros.
  2. Ingresar nombre y documento de cada pasajero.
  3. Confirmar la operación dentro de una transacción atómica.
* **Resultado esperado:** Se inserta el registro en `booking` con `status = 'confirmed'`, se guardan los 2 registros en `passenger` y la disponibilidad de la salida se reduce a `18` cupos.

---

### VAL-04: Validación de límite de cupos disponibles (Reservas)
* **Objetivo:** Garantizar que no se sobrevenda una salida programada cuando la cantidad de pasajeros solicitados supera los asientos disponibles.
* **Precondiciones:** Salida con `total_seats = 15` y `14` asientos ya ocupados por reservas con `status = 'confirmed'` (solo `1` cupo libre).
* **Datos de entrada:**
  * Solicitud de reserva para `passenger_count = 2`.
* **Pasos:**
  1. Intentar registrar una nueva reserva para 2 pasajeros en dicha salida.
  2. Consultar el estado de las tablas `booking` y `passenger`.
* **Resultado esperado:** La operación es rechazada (o registrada como `rejected` según el flujo del servicio), sin comprometer la integridad de los cupos ni dejar pasajeros huérfanos en la base de datos.

---

### VAL-05: Cifrado en reposo y unicidad de documentos por reserva (Reservas)
* **Objetivo:** Verificar que los documentos de identidad de los pasajeros se almacenen cifrados y no se repitan dentro de una misma reserva.
* **Precondiciones:** Variable `DATA_KEY` válida configurada en `.env`.
* **Datos de entrada:**
  * Pasajero 1: `"Camila Rojas"`, documento `"18.456.789-2"`.
  * Pasajero 2 (duplicado): `"Camila Rojas"`, documento `"18.456.789-2"`.
* **Pasos:**
  1. Consultar directamente la columna `document` en la tabla `passenger` tras crear una reserva.
  2. Verificar el descifrado mediante `crypto.decrypt()`.
  3. Intentar insertar dos pasajeros con el mismo documento bajo el mismo `booking_id`.
* **Resultado esperado:** En la base de datos el documento se almacena como token Fernet ilegible en texto plano, se descifra correctamente al consultarlo desde la aplicación, y la base de datos bloquea documentos duplicados en una misma reserva (`UNIQUE (booking_id, document)`).