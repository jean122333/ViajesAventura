# Roles y responsabilidades del equipo (4.1.3)

Equipo: **J** y **JG**. Las responsabilidades salen de las tareas asignadas en Jira (Sprint 0). Los roles Scrum marcados *(definir)* los completa el equipo: no se asignan aquí.

## Roles Scrum

| Rol | Responsabilidad | Asignado a |
|---|---|---|
| Product Owner | Mantiene y prioriza el Product Backlog; valida los requisitos con el cliente | *(definir)* |
| Scrum Master | Facilita las ceremonias y retira impedimentos | *(definir)* |
| Equipo de desarrollo | Diseña, programa, prueba y documenta cada historia | J y JG |

## Reparto del desarrollo

| Área | J | JG |
|---|---|---|
| Requisitos e informe | RF/RNF, HU y épicas, revisión con IA, matriz de trazabilidad | Informe (SCRUM-16, sin asignar), reglas de negocio |
| Modelado | UML de casos de uso y de clases | 3 BPMN, esquema de base de datos |
| Código | Dominio, servicios y menús de destino, paquete y reserva; DAO de paquete y reserva (SCRUM-41); permisos y autenticación; tests de servicios | Conexión, `base_dao`, creación y semilla de la BD, usuario y pasajero, validaciones, tests de persistencia |
| Base de datos | – | SQLite y MySQL (XAMPP) |

## Justificación
Cada integrante es dueño de áreas distintas (J: dominio, `services` y `menus`; JG: conexión, BD, usuario y pasajero), de modo que el trabajo se integra por interfaces (DAO) y casi no hay edición simultánea de los mismos archivos. Las tareas de integración se registran como "Participación en el armado de archivos" en ambos.
