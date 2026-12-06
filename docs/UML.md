# Diagramas UML (código PlantUML)

Pegar cada bloque en https://www.plantuml.com/plantuml o en draw.io (Insertar → Avanzado → PlantUML) y exportar la imagen para el informe. Reflejan el código actual del repositorio.

## Casos de uso (alto nivel, igual a `UML_4_CasoUso_AltoNivel.drawio`)

Detalle por caso (include/extend): un `.drawio` por CU en `detallados/` y su tabla en Word.

```plantuml
@startuml
left to right direction
actor Administrador as A
actor Usuario as U
rectangle "Sistema Viajes Aventura" {
  usecase "CU-04 Iniciar sesión" as CU04
  usecase "CU-05 Cerrar sesión" as CU05
  usecase "CU-01 Gestionar destinos" as CU01
  usecase "CU-02 Gestionar paquetes" as CU02
  usecase "CU-03 Consultar reservas de clientes" as CU03
  usecase "CU-06 Registrarse" as CU06
  usecase "CU-07 Consultar disponibilidad de paquetes" as CU07
  usecase "CU-08 Realizar reserva" as CU08
  usecase "CU-09 Consultar mi historial de reservas" as CU09
}
A --> CU04
A --> CU05
A --> CU01
A --> CU02
A --> CU03
U --> CU04
U --> CU05
U --> CU06
U --> CU07
U --> CU08
U --> CU09
@enduml
```

> CU-03 no tiene RF ni código (ver `REVISION_DIAGRAMAS.md`).

## Clases (dominio)

Archivo draw.io: `diagramas/UML_Clases.drawio`. Los atributos son privados (`-`): se leen y asignan por propiedades que validan cada asignación; `validate()` es polimórfico (cada subclase revisa sus reglas).

```plantuml
@startuml
abstract class Entity {
  +validate() {abstract}
  +__eq__(other)
  +__repr__()
}
class Destination {
  -id
  -name
  -country
  -description
  -active
  +validate()
}
class User {
  -id
  -name
  -email
  -password_hash
  -role
  +validate()
}
class Package {
  -id
  -name
  -description
  -active
  +validate()
}
class PackageStage {
  -id
  -position
  -cost
  +validate()
}
class PackageDeparture {
  -id
  -start_date
  -end_date
  -price
  -total_seats
  +validate()
}
class Booking {
  -id
  -unit_price
  -passenger_count
  -status
  -created_at
  +validate()
}
class Passenger {
  -id
  -name
  -document
  +validate()
}
Entity <|-- Destination
Entity <|-- User
Entity <|-- Package
Entity <|-- PackageStage
Entity <|-- PackageDeparture
Entity <|-- Booking
Entity <|-- Passenger
Package "1" *-- "0..*" PackageStage : etapas (ofertable con 2 o más)
Destination "1" <-- "0..*" PackageStage : usa
Package "1" *-- "0..*" PackageDeparture : salidas
PackageDeparture "1" <-- "0..*" Booking : reservada en
User "1" <-- "0..*" Booking : realiza
Booking "1" *-- "0..*" Passenger : incluye (una reserva rechazada no tiene pasajeros)
@enduml
```

## Persistencia (DAO)

```plantuml
@startuml
class DestinationDAO { +create() +get() +list() +update() +withdraw() +delete() +count_packages() }
class PackageDAO { +create() +get() +list() +add_stage() +list_stages() +total_cost() +create_departure() +get_departure() +list_departures() +occupied_seats() +count_bookings() }
class UserDAO { +create() +get() +get_by_email() }
class BookingDAO { +create() +get() +list_by_user() +add_passenger() +list_passengers() }
class base_dao <<module>> { +query() +execute_write() +transaction() }
class crypto <<module>> { +encrypt() +decrypt() +check_key() }
DestinationDAO ..> base_dao
PackageDAO ..> base_dao
UserDAO ..> base_dao
BookingDAO ..> base_dao
BookingDAO ..> crypto : documento cifrado
@enduml
```

## Capas (referencia)

`menus` → `services` (reglas de negocio, `BusinessError`) → `persistence` (DAO, único lugar con SQL) → base de datos. `domain` es usado por todas las capas y no contiene SQL.
