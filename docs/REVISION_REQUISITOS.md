# Revisión crítica de requisitos (SCRUM-17)

Alcance: RF/RNF de `Requerimientos_Ev4.docx`. Revisión de BPMN y UML: ver `REVISION_DIAGRAMAS.md`.

| # | Observación | Gravedad | Sugerencia concreta |
|---|---|---|---|
| 1 | RF-03 dice "eliminar", pero el negocio exige retirar los destinos usados en paquetes | Alta | Reescribir: "eliminar si no tiene paquetes; si los tiene, retirarlo (activo = 0)" |
| 2 | RF-06 no distingue costo de etapa, precio ofertado y fechas de salida | Alta | Separar: costo por etapa, y por salida fecha inicio/fin, precio y cupos |
| 3 | RF-07 "disponibilidad" no define qué se mide | Alta | Definir: cupos disponibles = totales − pasajeros de reservas confirmadas |
| 4 | RF-11 no dice qué pasa si no hay cupos | Alta | Agregar: la reserva que supera los cupos queda rechazada, dentro de una transacción |
| 5 | No hay RF de roles y permisos (administrador / cliente) | Alta | Agregar RF: solo el administrador gestiona destinos y paquetes |
| 6 | RF-08 "calcular costos en base a los destinos" no indica la fórmula | Media | Indicar: costo del paquete = suma de costos de sus etapas |
| 7 | RF-09 no lista los datos de registro ni reglas | Media | Indicar nombre, correo único y reglas de contraseña |
| 8 | RF-10 no define el comportamiento ante credenciales inválidas | Media | Agregar mensaje único y bloqueo tras intentos fallidos |
| 9 | RF-12 no define qué muestra el historial | Baja | Listar paquete, fecha, pasajeros, total y estado |
| 10 | RNF-01 "librerías oficiales" no es verificable | Media | Nombrar la librería: `bcrypt` (PyPI) |
| 11 | RNF-02 "rigurosa" no es medible | Media | Definir reglas: obligatorio, largo máximo, formato, rango; SQL parametrizado |
| 12 | RNF-03 "mecanismos seguros" es ambiguo | Media | Especificar: hash bcrypt y credenciales de BD solo en `.env` |
| 13 | RNF-04 no indica motor ni criterio de persistencia | Baja | Indicar SQLite y MySQL; los datos persisten tras reiniciar |
| 14 | RNF-05, RNF-06 y RNF-07 son restricciones del proyecto, no verificables como requisito | Baja | Dejar criterio de aceptación: código Python, capas, backlog en Jira |
| 15 | Los hitos (retiro de destino, rechazo por cupos) no tienen RF propio; el seguimiento por etapas no aparece en la guía | Media | Cubrir los dos primeros con RF-03/RF-11 reescritos; confirmar con JG si el seguimiento sale del alcance |

## Registro de decisiones

| Observación | Decisión (aceptada/descartada) | Motivo | Cambio hecho |
|---|---|---|---|
|  |  |  |  |
