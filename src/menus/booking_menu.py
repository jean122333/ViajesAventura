"""Booking menu (customer): availability, book, history and booking detail."""
from src.menus import inputs
from src.menus.common import BOOKING_STATUS_LABELS, money, run_action
from src.services import booking_service, destination_service, package_service


def _offerable_packages():
    return [p for p in package_service.list_packages() if package_service.is_offerable(p.id)]


def _print_package(package):
    """Package header, itinerary and its departures with free seats. Returns the departures."""
    names = {d.id: d.name for d in destination_service.list_destinations(only_active=False)}
    route = " > ".join(names.get(s.destination_id, "?") for s in package_service.list_stages(package.id))
    print(f"\n[{package.id}] {package.name} - Costo base: {money(package_service.package_cost(package.id))}")
    print(f"    Itinerario: {route}")
    departures = package_service.list_departures(package.id)
    if not departures:
        print("    Sin salidas definidas.")
    for dep in departures:
        free = package_service.available_seats(dep.id)
        print(f"    Salida {dep.id}: {dep.start_date} a {dep.end_date} | {money(dep.price)} por pasajero | cupos: {free}")
    return departures


def show_availability(user=None):
    print("\n--- Paquetes y disponibilidad ---")
    packages = _offerable_packages()
    if not packages:
        print("No hay paquetes disponibles por ahora.")
    for package in packages:
        _print_package(package)


def _choose_departure():
    """Pick an offerable package, then one of its departures. Returns the departure or None."""
    packages = _offerable_packages()
    if not packages:
        print("No hay paquetes disponibles por ahora.")
        return None
    for package in packages:
        _print_package(package)
    departure_ids = {d.id for p in packages for d in package_service.list_departures(p.id)}
    if not departure_ids:
        return None
    departure_id = inputs.ask_option("\nID de la salida a reservar", sorted(departure_ids))
    return package_service.get_departure(departure_id) if departure_id is not None else None


def make_booking(user):
    print("\n--- Reservar ---")
    departure = _choose_departure()
    if departure is None:
        return
    free = package_service.available_seats(departure.id)
    count = inputs.ask_int(
        f"Cantidad de pasajeros (1 a {booking_service.MAX_PASSENGERS})",
        minimum=1, maximum=booking_service.MAX_PASSENGERS,
    )
    if count is None:
        return
    if count > free:
        print(f"Aviso: solo quedan {free} cupo(s). La reserva será rechazada.")
    passengers = []
    for number in range(1, count + 1):
        name = inputs.ask_text(f"Pasajero {number} - nombre", min_length=2, max_length=60)
        if name is None:
            return
        document = inputs.ask_text(f"Pasajero {number} - documento", min_length=5, max_length=20)
        if document is None:
            return
        passengers.append({"name": name, "document": document})
    print(f"Total estimado: {money(departure.price * count)}")
    if not inputs.ask_yes_no("¿Confirmar reserva?"):
        print("Reserva cancelada.")
        return
    booking = booking_service.book(user.id, departure.id, passengers)
    if booking.status == "confirmed":
        print(f"Reserva #{booking.id} confirmada. Total: {money(booking.unit_price * booking.passenger_count)}.")
    else:
        print(f"Reserva #{booking.id} rechazada: no hay cupos suficientes.")


def show_history(user):
    print("\n--- Mis reservas ---")
    bookings = booking_service.list_by_user(user.id)
    if not bookings:
        print("Aún no tiene reservas.")
        return
    print(f"{'N°':<5}{'Paquete':<26}{'Salida':<12}{'Pas.':<6}{'Total':<14}Estado")
    for b in bookings:
        departure = package_service.get_departure(b.departure_id)
        package = package_service.get_package(departure.package_id)
        print(
            f"{b.id:<5}{package.name:<26}{departure.start_date:<12}{b.passenger_count:<6}"
            f"{money(b.unit_price * b.passenger_count):<14}{BOOKING_STATUS_LABELS.get(b.status, b.status)}"
        )
    booking_id = inputs.ask_int("N° de reserva para ver sus pasajeros (0 para volver)", minimum=0, maximum=999999)
    if not booking_id:
        return
    booking, passengers = booking_service.get_user_booking(user.id, booking_id)
    if not passengers:
        print("Reserva rechazada: no tiene pasajeros registrados.")
    for p in passengers:
        print(f"  - {p.name} ({p.document})")


def booking_menu(user):
    actions = {"1": show_availability, "2": make_booking, "3": show_history}
    while True:
        print("\n=== MIS RESERVAS ===")
        print("1. Ver paquetes y disponibilidad")
        print("2. Reservar un paquete")
        print("3. Ver mi historial de reservas")
        print("0. Volver")
        option = inputs.ask_option("Seleccione una opción", ["1", "2", "3", "0"])
        if option in (None, "0"):
            inputs.clear_screen()
            return
        run_action(actions[option], user)
