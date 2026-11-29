"""Consultas de solo lectura. Cada pestaña conserva sus propios filtros."""

import tkinter as tk
from datetime import datetime, timedelta
from tkinter import ttk

from interfaz.formato import formatear_fecha, formatear_pesos

ESTADIAS = (
    ("patente", "Patente", 85), ("fecha_ingreso", "Ingreso", 145),
    ("fecha_salida", "Salida", 145), ("duracion_segundos", "Duración", 90),
    ("modalidad", "Modalidad", 85), ("monto", "Monto", 85),
)
PAGOS = (
    ("pago_id", "N.º pago", 75), ("patente", "Patente", 85),
    ("fecha_pago", "Fecha de pago", 145), ("modalidad", "Modalidad", 85),
    ("monto", "Monto", 85),
)
RECAUDACION = (("concepto", "Modalidad", 150), ("monto", "Recaudado", 120))


def _fecha(texto):
    if not texto.strip():
        return None
    try:
        return datetime.strptime(texto.strip(), "%d/%m/%Y")
    except ValueError:
        raise ValueError("Escribe las fechas como dd/mm/aaaa.") from None


def _mostrar(campo, valor):
    if valor is None:
        return "En curso" if campo == "fecha_salida" else "—"
    if campo == "monto":
        return formatear_pesos(valor)
    if campo == "duracion_segundos":
        return str(timedelta(seconds=valor))
    if isinstance(valor, datetime):
        return formatear_fecha(valor)
    return valor


class PantallaConsulta(ttk.Frame):
    def __init__(self, padre, listar, columnas, fecha_referencia, generar_reporte=None):
        super().__init__(padre, padding=10)
        self.listar = listar
        self.columnas = columnas
        self.generar_reporte = generar_reporte
        filtros = ttk.LabelFrame(self, text=f"Filtros por fecha de {fecha_referencia}", padding=6)
        filtros.pack(fill="x")
        self.patente = tk.StringVar(self)
        self.desde = tk.StringVar(self)
        self.hasta = tk.StringVar(self)
        self.modalidad = tk.StringVar(self, value="Todas")
        campos = (
            ("Patente", self.patente), ("Desde (incluida)", self.desde),
            ("Hasta (excluida)", self.hasta), ("Modalidad", self.modalidad),
        )
        for i, (etiqueta, variable) in enumerate(campos):
            ttk.Label(filtros, text=etiqueta).grid(row=0, column=i, sticky="w", padx=3)
            if variable is self.modalidad:
                control = ttk.Combobox(filtros, textvariable=variable, state="readonly",
                                       values=("Todas", "minuto", "diaria", "mensual"), width=10)
            else:
                control = ttk.Entry(filtros, textvariable=variable, width=14)
            control.grid(row=1, column=i, sticky="ew", padx=3)
            filtros.columnconfigure(i, weight=1)
            control.bind("<Return>", lambda evento: self.actualizar())
        ttk.Label(filtros, text="Fechas en dd/mm/aaaa").grid(row=2, column=1, columnspan=2, sticky="w")
        self.boton = ttk.Button(filtros, text="Actualizar", command=self.actualizar)
        self.boton.grid(row=1, column=4, padx=4)

        marco = ttk.Frame(self)
        marco.pack(fill="both", expand=True, pady=8)
        marco.columnconfigure(0, weight=1)
        marco.rowconfigure(0, weight=1)
        claves = [clave for clave, _, _ in columnas]
        self.tabla = ttk.Treeview(marco, columns=claves, show="headings")
        for clave, titulo, ancho in columnas:
            self.tabla.heading(clave, text=titulo)
            self.tabla.column(clave, width=ancho, minwidth=ancho,
                              anchor="e" if clave == "monto" else "w")
        self.tabla.grid(row=0, column=0, sticky="nsew")
        vertical = ttk.Scrollbar(marco, orient="vertical", command=self.tabla.yview)
        horizontal = ttk.Scrollbar(marco, orient="horizontal", command=self.tabla.xview)
        vertical.grid(row=0, column=1, sticky="ns")
        horizontal.grid(row=1, column=0, sticky="ew")
        self.tabla.configure(yscrollcommand=vertical.set, xscrollcommand=horizontal.set)
        self.estado = tk.StringVar(self)
        ttk.Label(self, textvariable=self.estado, wraplength=570).pack(anchor="w")
        self.bind("<Map>", lambda evento: self.actualizar())

    def actualizar(self):
        self.tabla.delete(*self.tabla.get_children())
        try:
            desde, hasta = _fecha(self.desde.get()), _fecha(self.hasta.get())
            if desde and hasta and hasta <= desde:
                raise ValueError("Hasta debe ser posterior a Desde.")
            modalidad = self.modalidad.get()
            registros = self.listar(
                patente=self.patente.get().strip().upper() or None,
                fecha_desde=desde, fecha_hasta=hasta,
                modalidad=None if modalidad == "Todas" else modalidad,
            )
            sin_resultados = not registros
            if self.generar_reporte is not None:
                totales = self.generar_reporte(registros)
                registros = [
                    {"concepto": etiqueta, "monto": totales[clave]}
                    for clave, etiqueta in (("total", "Total"), ("minuto", "Por minuto"),
                                            ("diaria", "Diaria"), ("mensual", "Mensual"))
                ]
            filas = [
                [_mostrar(clave, registro[clave]) for clave, _, _ in self.columnas]
                for registro in registros
            ]
        except ValueError as error:
            self.estado.set(str(error))
            return
        except Exception:
            self.estado.set("No se pudo cargar la consulta. Vuelve a pulsar Actualizar.")
            return

        for fila in filas:
            self.tabla.insert("", "end", values=fila)
        self.estado.set("Sin resultados para estos filtros." if sin_resultados else "Consulta actualizada.")
