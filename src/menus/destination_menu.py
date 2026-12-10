"""Destination menu (admin). Calls only destination_service and inputs."""
from src.menus import inputs
from src.menus.common import admin_only, run_action
from src.services import destination_service


def _print_destinations(destinations):
    if not destinations:
        print("No hay destinos para mostrar.")
        return
    print(f"{'ID':<5}{'Nombre':<26}{'País':<20}{'Estado':<10}Descripción")
    for d in destinations:
        state = "Activo" if d.active else "Retirado"
        print(f"{d.id:<5}{d.name:<26}{d.country:<20}{state:<10}{d.description}")


def create_destination():
    print("\n--- Crear destino ---")
    name = inputs.ask_text("Nombre", min_length=2, max_length=60)
    if name is None:
        return
    country = inputs.ask_text("País", min_length=2, max_length=50)
    if country is None:
        return
    description = inputs.ask_text("Descripción (opcional)", required=False, max_length=250)
    if description is None:
        return
    destination = destination_service.create_destination(name, country, description)
    print(f"Destino creado: {destination.name} ({destination.country}), ID {destination.id}.")


def list_destinations(only_active):
    print("\n--- Destinos activos ---" if only_active else "\n--- Todos los destinos ---")
    _print_destinations(destination_service.list_destinations(only_active))


def modify_destination():
    print("\n--- Modificar destino ---")
    _print_destinations(destination_service.list_destinations(only_active=False))
    destination_id = inputs.ask_int("ID del destino a modificar", minimum=1, maximum=999999)
    if destination_id is None:
        return
    current = destination_service.get_destination(destination_id)
    print("Deje vacío un campo para mantener su valor actual.")
    name = inputs.ask_text(f"Nombre [{current.name}]", required=False, min_length=2, max_length=60)
    if name is None:
        return
    country = inputs.ask_text(f"País [{current.country}]", required=False, min_length=2, max_length=50)
    if country is None:
        return
    description = inputs.ask_text(f"Descripción [{current.description}]", required=False, max_length=250)
    if description is None:
        return
    updated = destination_service.modify_destination(
        destination_id,
        name or current.name,
        country or current.country,
        description or current.description,
    )
    print(f"Destino actualizado: {updated.name} ({updated.country}).")


def withdraw_or_delete_destination():
    print("\n--- Retirar o eliminar destino ---")
    _print_destinations(destination_service.list_destinations(only_active=False))
    destination_id = inputs.ask_int("ID del destino", minimum=1, maximum=999999)
    if destination_id is None:
        return
    destination_service.get_destination(destination_id)  # fails early if it does not exist
    print("Si el destino pertenece a algún paquete se retirará; si no, se eliminará.")
    if not inputs.ask_yes_no("¿Confirmar?"):
        print("Operación cancelada.")
        return
    result = destination_service.delete_or_withdraw_destination(destination_id)
    if result == "withdrawn":
        print("El destino pertenece a paquetes: quedó retirado (no se borró).")
    else:
        print("Destino eliminado correctamente.")


def destination_menu(user):
    if not admin_only(user):
        return
    while True:
        print("\n=== GESTIÓN DE DESTINOS ===")
        print("1. Crear destino")
        print("2. Listar destinos activos")
        print("3. Listar todos los destinos")
        print("4. Modificar destino")
        print("5. Retirar o eliminar destino")
        print("0. Volver")
        option = inputs.ask_option("Seleccione una opción", ["1", "2", "3", "4", "5", "0"])
        if option in (None, "0"):
            inputs.clear_screen()
            return
        actions = {
            "1": (create_destination,),
            "2": (list_destinations, True),
            "3": (list_destinations, False),
            "4": (modify_destination,),
            "5": (withdraw_or_delete_destination,),
        }
        run_action(*actions[option])
