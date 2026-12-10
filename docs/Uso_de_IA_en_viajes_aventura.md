USO DE IA EN EL PROYECTO VIAJES AVENTURA

Criterio del equipo: la IA se usó como apoyo para revisar y proponer. En cada caso el equipo detectó o confirmó el problema, evaluó la sugerencia, la adaptó a nuestro código y la verificó (ejecución en XAMPP / WampServer y pruebas automáticas con unittest). Las decisiones de diseño y la versión final del código son del equipo.


SCRUM-17 - Revisión de requerimientos funcionales y no funcionales (RF y RNF)

Le pedimos a la IA que revisara críticamente nuestros RF y RNF. Entregó 15 observaciones (documentadas en docs/REVISION_REQUISITOS.md), sobre todo ambigüedades y requisitos no verificables. Las revisamos una por una y decidimos cuáles aplicar:

- RF-03 "eliminar destino" chocaba con la regla de negocio de no borrar destinos usados en paquetes. Decisión: reescribirlo como "eliminar si no tiene paquetes; si los tiene, retirarlo (baja lógica)". Quedó implementado en el código.
- RF-07 "disponibilidad" no definía qué se mide. Decisión: cupos disponibles = cupos totales - pasajeros de reservas confirmadas.
- RF-11 no decía qué ocurre sin cupos. Decisión: la reserva que supera los cupos se rechaza y se ejecuta dentro de una transacción.
- No había un RF de roles. Decisión: agregar permisos por rol (administrador / cliente); solo el administrador gestiona destinos y paquetes.
- RNF-01 ("librerías oficiales") y RNF-03 ("mecanismos seguros") no eran verificables. Decisión: nombrar bcrypt (PyPI), el cifrado de datos sensibles y las credenciales solo en .env.
- RNF-02 ("validación rigurosa") no era medible. Decisión: definir reglas concretas (obligatorio, largo, formato, rango) y SQL parametrizado.
- RF-06 no distinguía costo de etapa, precio ofertado y fechas de salida. Decisión: separar el costo por etapa (package_stage) de la salida con fecha de inicio, fecha de fin, precio y cupos (package_departure).
- RF-08 no indicaba la fórmula de costo. Decisión: costo del paquete = suma de los costos de sus etapas.
- RF-09 no listaba los datos de registro. Decisión: nombre, correo único y reglas de contraseña.
- RF-10 no definía el comportamiento ante credenciales inválidas. Decisión: un único mensaje de error (para no revelar si el correo existe) y bloqueo temporal tras varios intentos fallidos.
- RF-12 no definía qué muestra el historial. Decisión: paquete, fecha, pasajeros, total y estado de cada reserva.
- RNF-04 no indicaba motor ni criterio de persistencia. Decisión: SQLite y MySQL/MariaDB, con los datos persistiendo al reiniciar el sistema.
- RNF-05, RNF-06 y RNF-07 eran restricciones del proyecto, no requisitos verificables. Decisión: dejarlos como criterios de aceptación (código en Python, arquitectura en capas y backlog en Jira).
- Seguimiento por etapas del viaje: la IA señaló que no estaba cubierto. Decisión: descartarlo y dejarlo fuera del alcance de esta entrega.


SCRUM-15 - Revisión de los diagramas BPMN

Revisamos los BPMN junto con la IA, que detectó errores específicos de flujo (dead-ends, bucles de validación, orden de pasos). Corregimos 2 dead-ends y estos casos:

1. Usuarios y reservas: faltaba la flecha entre "Iniciar sesión" y la compuerta "¿Qué acción desea realizar?". La IA señaló el hueco y nosotros trazamos el flujo.
2. Usuarios y reservas: la etiqueta "ver historial" quedó sin flecha desde "Consultar reservas del usuario en Booking". Se trazó el flujo de secuencia desde la compuerta hasta esa tarea.
3. Gestión de destinos, rama Eliminar: antes de "Seleccionar destino a eliminar" el sistema no listaba los destinos. Se agregó la tarea "Consultar tabla Destination en BD" antes de la selección.
4. Gestión de paquetes: en "¿Seleccionó al menos 1?" y "¿Fechas y datos validados?", los bucles de la rama (No) volvían bien al formulario, pero no había salida si no existían destinos activos o si el usuario desistía. Se agregó una validación previa de destinos disponibles y la compuerta "¿Desea reintentar?" para volver al menú.


SCRUM-16 - Uso de IA en la implementación y pruebas del código

Durante la integración de seed_db.py, diagnostic.py y los módulos de usuarios y reservas con MySQL/MariaDB, usamos la IA como apoyo para resolver los errores que encontramos al probar. Cada propuesta se adaptó a la arquitectura en capas del proyecto y se verificó.

Poblado de datos (seed_db.py)
- Problema (lo detectamos al probar en XAMPP): al ejecutar el script más de una vez se duplicaban destinos y paquetes, o fallaba por nombres repetidos.
- Apoyo de la IA: sugirió consultar antes de insertar.
- Decisión del equipo: aplicamos SELECT antes de INSERT, de modo que el script solo inserta lo que aún no existe y se puede repetir sin duplicar datos.

Orden de claves foráneas (seed_db.py)
- Problema: MySQL rechazaba las etapas y salidas porque se asociaban antes de tener el ID del paquete.
- Apoyo de la IA: indicó la causa (orden de carga).
- Decisión del equipo: cargar por jerarquía (destination -> travel_package -> package_stage -> package_departure), guardando el ID generado en cada paso.

Diagnóstico del entorno (diagnostic.py)
- Problema: si el servidor estaba apagado o faltaba DATA_KEY en .env, el programa se caía sin explicar el motivo.
- Apoyo de la IA: propuso un script de verificación previa.
- Decisión del equipo: diagnostic.py revisa la conexión, comprueba que existan las 7 tablas y valida DATA_KEY antes de ejecutar el sistema. Los mensajes de error los redactamos nosotros.

Cifrado de documentos de pasajeros
- Problema: al guardar con Fernet en MySQL, el historial fallaba al descifrar por diferencia entre bytes y texto.
- Apoyo de la IA: explicó el conflicto de tipos.
- Decisión del equipo: guardar el dato cifrado como texto (utf-8) y convertirlo a bytes al leerlo. Lo verificamos con una prueba automática que comprueba que el documento no queda en texto plano en la base de datos.

Control de cupos en reservas
- Problema: si fallaba el registro de un pasajero a mitad del proceso, los cupos quedaban descontados.
- Apoyo de la IA: sugirió usar una transacción.
- Decisión del equipo: implementamos transaction() en base_dao y agrupamos reserva, pasajeros y control de cupos en un solo bloque con commit y rollback. Lo cubrimos con pruebas (por ejemplo, una validación fallida no deja reserva guardada).

Eliminación de destinos en uso
- Problema: borrar un destino asociado a un paquete provocaba un error de llave foránea y cerraba el programa.
- Apoyo de la IA: planteó revisar las dependencias antes de borrar.
- Decisión del equipo: si el destino tiene paquetes, se aplica baja lógica (active = 0); si no, se elimina. Está cubierto por pruebas.

Validación de login y registro
- Problema: los correos con mayúsculas no coincidían al iniciar sesión y bcrypt fallaba al comparar tipos distintos.
- Apoyo de la IA: identificó ambas causas.
- Decisión del equipo: normalizar el correo a minúsculas y codificar la contraseña en utf-8 antes de validarla. Además, por decisión propia, endurecimos las reglas de contraseña (mínimo 10 caracteres, mayúscula, minúscula, número y símbolo) y mantuvimos el bloqueo por intentos fallidos.
