from datetime import date

from dominio.etapa_paquete import EtapaPaquete


class CreacionPaquete:
    def __init__(self):
        self.etapa = EtapaPaquete.SELECCION_DESTINOS
        self.destinos = []
        self.nombre = ""
        self.fecha_inicio: date | None = None
        self.fecha_fin: date | None = None
        self.cupos_disponibles = 0
        self.costo_total = 0.0

    def _validar_etapa(self, esperada: EtapaPaquete):
        if self.etapa != esperada:
            raise ValueError(f"La etapa actual es: {self.etapa.value}.")

    def seleccionar_destinos(self, destinos: list):
        """Cada destino debe tener los atributos is_available y base_cost."""
        self._validar_etapa(EtapaPaquete.SELECCION_DESTINOS)
        if not destinos:
            raise ValueError("Debe seleccionar al menos un destino.")
        if not all(d.is_available for d in destinos):
            raise ValueError("Hay destinos que no están disponibles.")
        self.destinos = list(destinos)
        self.etapa = EtapaPaquete.DEFINICION_DATOS

    def definir_datos(self, nombre: str, fecha_inicio: str, fecha_fin: str, cupos: int):
        """Las fechas se ingresan con formato AAAA-MM-DD."""
        self._validar_etapa(EtapaPaquete.DEFINICION_DATOS)
        nombre = nombre.strip()
        if not nombre:
            raise ValueError("El nombre del paquete no puede estar vacío.")
        try:
            inicio = date.fromisoformat(fecha_inicio.strip())
            fin = date.fromisoformat(fecha_fin.strip())
        except ValueError:
            raise ValueError("Fecha inválida. Use el formato AAAA-MM-DD.")
        if fin < inicio:
            raise ValueError("La fecha de fin no puede ser anterior a la de inicio.")
        cupos = int(cupos)
        if cupos <= 0:
            raise ValueError("Los cupos deben ser mayores que 0.")

        self.nombre = nombre
        self.fecha_inicio = inicio
        self.fecha_fin = fin
        self.cupos_disponibles = cupos
        self.etapa = EtapaPaquete.CALCULO_COSTO

    def calcular_costo_total(self) -> float:
        self._validar_etapa(EtapaPaquete.CALCULO_COSTO)
        self.costo_total = sum(d.base_cost for d in self.destinos)
        self.etapa = EtapaPaquete.LISTO_PARA_REGISTRAR
        return self.costo_total
