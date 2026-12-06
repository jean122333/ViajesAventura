# Evaluación de seguridad

Criterios técnicos aplicados: OWASP (autenticación, inyección, exposición de datos sensibles). Cada punto se verifica en el código o en las pruebas (`tests/test_authentication.py`).

| Criterio | Estado | Evidencia |
|---|---|---|
| Contraseñas nunca en texto plano | Cumple | `authentication.py`: solo se guarda el hash bcrypt (`password_hash`) |
| Librería oficial de seguridad | Cumple | `bcrypt` desde PyPI (`requirements.txt`) |
| Validación de credenciales | Cumple | Correo con formato válido; contraseña de 8 a 72 bytes, con letra y número |
| Mensaje de error que no revela si el correo existe | Cumple | Un único mensaje; se ejecuta una comparación bcrypt también cuando el correo no existe |
| Protección contra fuerza bruta | Cumple (básico) | Bloqueo de 5 minutos tras 5 intentos fallidos (en memoria, por correo) |
| Datos personales cifrados en reposo | Cumple | El documento del pasajero se guarda cifrado (Fernet, librería `cryptography`) con clave `DATA_KEY` solo en `.env`; `tests/test_booking_service.py` comprueba que no queda en texto plano |
| Inyección SQL | Cumple | Solo consultas con parámetros `?`, y únicamente en `src/persistence` |
| Credenciales de base de datos fuera del código | Cumple | Solo en `.env`; `.env` está en `.gitignore`; `.env.example` solo con valores de ejemplo |
| Contraseñas y trazas fuera de pantalla y logs | Cumple | `getpass` oculta la contraseña; los errores inesperados van a `logs/app.log` sin contraseñas y el usuario ve un mensaje corto |
| Control de acceso por rol | Cumple | `permissions.require_admin`; el registro público solo crea clientes |
| Validación de entradas | Cumple | `Entity.validate()` en cada clase: largo máximo, caracteres de control, formato, rangos |

## Mejoras identificadas (pendientes o limitadas)
- El bloqueo por intentos fallidos vive en memoria: se reinicia al cerrar el programa. Mejora: guardar los intentos en la base de datos.
- No hay recuperación ni cambio de contraseña.
- Si se pierde `DATA_KEY`, los documentos cifrados no se pueden recuperar (guardar la clave en un lugar seguro, fuera del repositorio).
- En consolas donde `getpass` no puede ocultar la entrada, la contraseña puede verse al escribirla.
- La conexión MySQL (SSL, usuario con privilegios mínimos) depende de la configuración de JG.

> Completar en el informe: qué recomendaciones se pidieron a la IA para esta evaluación y cuáles se aceptaron o descartaron (ver `REGISTRO_USO_IA.md`).
