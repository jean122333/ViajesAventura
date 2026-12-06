#etapa_paquete
from enum import Enum


class EtapaPaquete(Enum):
    """Etapas del proceso 'Crear paquete' según el BPMN."""

    SELECCION_DESTINOS = "Seleccionar destinos"
    DEFINICION_DATOS = "Definir nombre, fechas y cupos"
    CALCULO_COSTO = "Calcular costo total"
    LISTO_PARA_REGISTRAR = "Listo para registrar"
