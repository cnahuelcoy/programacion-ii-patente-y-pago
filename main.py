"""Punto de entrada de "Patente y Pago"."""

from tkinter import messagebox

from interfaz.ventana_principal import VentanaPrincipal
from persistencia.conexion import crear_tablas
from persistencia.consultas import listar_historial_estadias, listar_pagos, listar_vehiculos_presentes
from persistencia.ingresos import registrar_ingreso
from persistencia.vehiculos import registrar_vehiculo, listar_vehiculos
from reportes import generar_reporte_recaudacion
from servicios import contratar_suscripcion, registrar_salida


def main():
    try:
        crear_tablas()
    except ValueError as error:
        messagebox.showerror("No se pudo preparar la base de datos", str(error))
        return
    ventana = VentanaPrincipal(
        registrar_vehiculo, listar_vehiculos, registrar_ingreso,
        registrar_salida=registrar_salida,
        contratar_suscripcion=contratar_suscripcion,
        listar_vehiculos_presentes=listar_vehiculos_presentes,
        listar_historial_estadias=listar_historial_estadias,
        listar_pagos=listar_pagos,
        generar_reporte_recaudacion=generar_reporte_recaudacion,
    )
    ventana.mainloop()


if __name__ == "__main__":
    main()
