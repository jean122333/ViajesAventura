"""Package menu (admin only): create package, add stages, define departures, view cost/seats."""
from src.menus import inputs
from src.menus.common import admin_only, money, run_action
from src.services import destination_service, package_service


def _print_packages(packages):
    if not packages:
        print("No hay paquetes registrados.")
        return
    print(f"{'ID':<5}{'Nombre':<30}{'Estado':<10}Descripción")
    for p in packages:
        print(f"{p.id:<5}{p.name:<30}{'Activo' if p.active else 'Retirado':<10}{p.description}")


def _choose_package():
    packages = package_service.list_packages(only_active=False)
    _print_packages(packages)
    if not packages:
        return None
    return inputs.ask_int("ID del paquete", minimum=1, maximum=999999)


def create_package():
    print("\n--- Crear paquete ---")
    name = inputs.ask_text("Nombre del paquete", min_length=3, max_length=80)
    if name is None:
        return
    description = inputs.ask_text("Descripción (opcional)", required=False, max_length=300)
    if description is None:
        return
    package = package_service.create_package(name, description)
    print(f"Paquete creado: {package.name}, ID {package.id}. Agregue al menos 2 etapas para ofertarlo.")


def add_stage():
    print("\n--- Agregar etapa ---")
    package_id = _choose_package()
    if package_id is None:
        return
    package_service.get_package(package_id)
    current = package_service.list_stages(package_id)
    print(f"El paquete tiene {len(current)} etapa(s).")
    destinations = destination_service.list_destinations(only_active=True)
    if not destinations:
        print("No hay destinos activos. Cree uno primero.")
        return
    for d in destinations:
        print(f"  {d.id}. {d.name} ({d.country})")
    destination_id = inputs.ask_int("ID del destino", minimum=1, maximum=999999)
    if destination_id is None:
        return
    position = inputs.ask_int(
        f"Orden en el itinerario (siguiente sugerido: {len(current) + 1})",
        minimum=1,
        maximum=50,
    )
    if position is None:
        return
    cost_text = inputs.ask_text("Costo de la etapa", min_length=1, max_length=15)
    if cost_text is None:
        return
    stage = package_service.add_stage(package_id, destination_id, position, cost_text)
    print(f"Etapa agregada en la posición {stage.position}.")


def define_departure():
    print("\n--- Definir salida ---")
    package_id = _choose_package()
    if package_id is None:
        return
    package_service.get_package(package_id)
    start = inputs.ask_text("Fecha de inicio (AAAA-MM-DD)", min_length=10, max_length=10)
    if start is None:
        return
    end = inputs.ask_text("Fecha de fin (AAAA-MM-DD)", min_length=10, max_length=10)
    if end is None:
        return
    price = inputs.ask_text("Precio por pasajero", min_length=1, max_length=15)
    if price is None:
        return
    seats = inputs.ask_text("Cupos totales", min_length=1, max_length=5)
    if seats is None:
        return
    departure = package_service.define_departure(package_id, start, end, price, seats)
    print(f"Salida definida: {departure.start_date} a {departure.end_date}, ID {departure.id}.")


def view_package_detail():
    print("\n--- Detalle de paquete ---")
    package_id = _choose_package()
    if package_id is None:
        return
    package = package_service.get_package(package_id)
    names = {d.id: f"{d.name} ({d.country})" for d in destination_service.list_destinations(False)}
    print(f"\nPaquete: {package.name}")
    stages = package_service.list_stages(package_id)
    if not stages:
        print("  Sin etapas.")
    for s in stages:
        print(f"  {s.position}. {names.get(s.destination_id, '?')} - {money(s.cost)}")
    print(f"Costo total (suma de etapas): {money(package_service.package_cost(package_id))}")
    print("Disponible para reservas:", "Sí" if package_service.is_offerable(package_id) else "No (requiere 2 o más etapas y estar activo)")
    departures = package_service.list_departures(package_id)
    if not departures:
        print("Sin salidas definidas.")
    for dep in departures:
        free = package_service.available_seats(dep.id)
        print(
            f"  Salida {dep.id}: {dep.start_date} a {dep.end_date} | "
            f"Precio: {money(dep.price)} | Cupos: {free} de {dep.total_seats} disponibles"
        )


def package_menu(user):
    if not admin_only(user):
        return
    while True:
        print("\n=== GESTIÓN DE PAQUETES ===")
        print("1. Crear paquete")
        print("2. Agregar etapa a un paquete")
        print("3. Definir salida")
        print("4. Ver paquetes, costos y cupos")
        print("0. Volver")
        option = inputs.ask_option("Seleccione una opción", ["1", "2", "3", "4", "0"])
        if option in (None, "0"):
            inputs.clear_screen()
            return
        actions = {"1": create_package, "2": add_stage, "3": define_departure, "4": view_package_detail}
        run_action(actions[option])
