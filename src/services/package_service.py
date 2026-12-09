"""Package business rules: stages, offerable check, departures, seats."""
from src.domain.package import Package
from src.domain.package_departure import PackageDeparture
from src.domain.package_stage import PackageStage
from src.persistence import base_dao
from src.persistence.package_dao import PackageDAO
from src.services import destination_service
from src.services.errors import BusinessError
from src.services.validation import build

MIN_STAGES_TO_OFFER = 2


def _require_package(package_id):
    package = PackageDAO.get(package_id)
    if package is None:
        raise BusinessError("El paquete no existe.")
    return package


def _to_number(value, label, cast):
    try:
        return cast(value)
    except (TypeError, ValueError):
        raise BusinessError(f"{label} debe ser un número válido.") from None


def list_packages(only_active=True):
    return PackageDAO.list(only_active)


def get_package(package_id):
    return _require_package(package_id)


def get_departure(departure_id):
    departure = PackageDAO.get_departure(departure_id)
    if departure is None:
        raise BusinessError("La salida no existe.")
    return departure


def create_package(name, description=""):
    package = build(Package, None, name, description)
    if any(p.name.casefold() == package.name.casefold() for p in PackageDAO.list(only_active=False)):
        raise BusinessError("Ya existe un paquete con ese nombre.")
    new_id = PackageDAO.create(package)
    return PackageDAO.get(new_id)


def add_stage(package_id, destination_id, position, cost):
    new_stage = build(
        PackageStage, None, package_id, destination_id,
        _to_number(position, "El orden", int), _to_number(cost, "El costo", float),
    )
    position = new_stage.position
    with base_dao.transaction():
        _require_package(package_id)
        if PackageDAO.count_bookings(package_id) > 0:
            raise BusinessError("El paquete ya tiene reservas: su itinerario no se puede editar.")
        destination = destination_service.get_destination(destination_id)
        if not destination.active:
            raise BusinessError("El destino está retirado y no se puede agregar a un paquete.")
        for stage in PackageDAO.list_stages(package_id):
            if stage.position == position:
                raise BusinessError("Ya existe una etapa con ese orden en el paquete.")
            if stage.destination_id == destination_id:
                raise BusinessError("Ese destino ya está en el paquete.")
        new_stage.id = PackageDAO.add_stage(new_stage)
    return new_stage


def define_departure(package_id, start_date, end_date, price, total_seats):
    departure = build(
        PackageDeparture, None, package_id, start_date, end_date,
        _to_number(price, "El precio", float), _to_number(total_seats, "Los cupos", int),
    )
    _require_package(package_id)
    if any(d.start_date == departure.start_date for d in PackageDAO.list_departures(package_id)):
        raise BusinessError("Ya existe una salida con esa fecha de inicio.")
    departure.id = PackageDAO.create_departure(departure)
    return departure


def list_stages(package_id):
    _require_package(package_id)
    return PackageDAO.list_stages(package_id)


def list_departures(package_id):
    _require_package(package_id)
    return PackageDAO.list_departures(package_id)


def package_cost(package_id):
    """Package cost = sum of its stage costs."""
    _require_package(package_id)
    return PackageDAO.total_cost(package_id)


def is_offerable(package_id):
    package = _require_package(package_id)
    return bool(package.active) and len(PackageDAO.list_stages(package_id)) >= MIN_STAGES_TO_OFFER


def available_seats(departure_id):
    departure = get_departure(departure_id)
    return departure.total_seats - PackageDAO.occupied_seats(departure_id)
