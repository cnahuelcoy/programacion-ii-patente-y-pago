from dominio.cobro_diario import CobroDiario
from dominio.cobro_mensual import CobroMensual
from dominio.cobro_por_minuto import CobroPorMinuto
from dominio.suscripciones import calcular_termino_suscripcion
from persistencia.salidas import registrar_salida as guardar_salida
from persistencia.suscripciones import registrar_suscripcion


TARIFA_MINUTO = 50
TARIFA_DIARIA = 5000
TARIFA_MENSUAL = 30000


def _calcular_importe(modalidad, ingreso, salida):
    cobros = {
        "minuto": CobroPorMinuto(TARIFA_MINUTO),
        "diaria": CobroDiario(TARIFA_DIARIA),
        "mensual": CobroMensual(TARIFA_MENSUAL),
    }
    if modalidad not in cobros:
        raise ValueError("La modalidad de la estadía no es válida.")
    return cobros[modalidad].calcular_importe(ingreso, salida)


def registrar_salida(patente, fecha_salida):
    return guardar_salida(patente, fecha_salida, calcular_importe=_calcular_importe)


def contratar_suscripcion(patente, fecha_inicio):
    termino = calcular_termino_suscripcion(fecha_inicio)
    monto = CobroMensual(TARIFA_MENSUAL).calcular_importe_contratacion()
    return registrar_suscripcion(patente, fecha_inicio, termino, monto)
