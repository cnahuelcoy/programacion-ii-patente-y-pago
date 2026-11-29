import tkinter as tk
import unittest
from datetime import datetime
from unittest.mock import Mock

from interfaz.pantalla_consulta import ESTADIAS, PAGOS, RECAUDACION, PantallaConsulta
from reportes import generar_reporte_recaudacion


class TestConsultas(unittest.TestCase):
    def setUp(self):
        self.raiz = tk.Tk()
        self.raiz.withdraw()
        self.addCleanup(self.raiz.destroy)
        self.pago = dict(pago_id=1, patente="DEMO01", modalidad="minuto",
                         fecha_pago=datetime(2026, 11, 2), monto=250)
        self.listar = Mock(return_value=[self.pago])

    def filas(self, pantalla):
        return [pantalla.tabla.item(i, "values") for i in pantalla.tabla.get_children()]

    def test_actualizar_con_filtros_y_sin_resultados(self):
        vista = PantallaConsulta(self.raiz, self.listar, PAGOS, "pago")
        vista.patente.set(" demo01 ")
        vista.desde.set("02/11/2026")
        vista.hasta.set("03/11/2026")
        vista.modalidad.set("minuto")
        vista.boton.invoke()
        self.listar.assert_called_once_with(patente="DEMO01", fecha_desde=datetime(2026, 11, 2),
                                            fecha_hasta=datetime(2026, 11, 3), modalidad="minuto")
        self.assertEqual(self.filas(vista), [("1", "DEMO01", "02/11/2026 00:00:00", "minuto", "$250")])
        self.listar.return_value = []
        vista.boton.invoke()
        self.assertEqual(self.filas(vista), [])
        self.assertIn("Sin resultados", vista.estado.get())

    def test_errores_y_recuperacion(self):
        vista = PantallaConsulta(self.raiz, self.listar, ESTADIAS, "ingreso")
        vista.desde.set("31/02/2026")
        vista.actualizar()
        self.assertIn("dd/mm/aaaa", vista.estado.get())
        vista.desde.set("02/11/2026")
        vista.hasta.set("02/11/2026")
        vista.actualizar()
        self.assertIn("posterior", vista.estado.get())
        self.listar.assert_not_called()
        vista.hasta.set("")
        self.listar.side_effect = RuntimeError("servicio fuera de línea")
        vista.actualizar()
        self.assertIn("No se pudo cargar", vista.estado.get())
        self.listar.side_effect = None
        self.listar.return_value = [dict(self.pago, fecha_ingreso=self.pago["fecha_pago"],
                                         fecha_salida=None, duracion_segundos=None, monto=None)]
        vista.actualizar()
        self.assertEqual(self.filas(vista)[0][2:], ("En curso", "—", "minuto", "—"))

    def test_recaudacion_cuenta_pagos_unicos_y_actualiza_ceros(self):
        mensual = dict(self.pago, pago_id=2, modalidad="mensual", monto=30000)
        diaria = dict(self.pago, pago_id=3, modalidad="diaria", monto=5000)
        self.listar.return_value = [self.pago, mensual, mensual, diaria]
        vista = PantallaConsulta(self.raiz, self.listar, RECAUDACION, "pago", generar_reporte_recaudacion)
        vista.actualizar()
        self.listar.assert_called_once_with(patente=None, fecha_desde=None, fecha_hasta=None, modalidad=None)
        self.assertEqual(self.filas(vista), [("Total", "$35.250"), ("Por minuto", "$250"),
                                            ("Diaria", "$5.000"), ("Mensual", "$30.000")])
        self.listar.return_value = []
        vista.actualizar()
        self.assertEqual([monto for _, monto in self.filas(vista)], ["$0"] * 4)
        self.assertIn("Sin resultados", vista.estado.get())
