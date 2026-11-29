from datetime import datetime, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from sqlalchemy import create_engine, event, select
from sqlalchemy.orm import sessionmaker

import main
import servicios
from interfaz.ventana_principal import VentanaPrincipal
from persistencia import conexion, consultas, ingresos, salidas, suscripciones, vehiculos
from persistencia.modelos import Estadia


class PruebasIntegracionServicios(unittest.TestCase):
    def setUp(self):
        directorio = TemporaryDirectory(prefix="integracion-servicios-")
        self.addCleanup(directorio.cleanup)
        ruta = Path(directorio.name) / "pruebas.db"
        self.motor = create_engine(f"sqlite:///{ruta.as_posix()}")
        self.addCleanup(self.motor.dispose)
        event.listen(self.motor, "connect", conexion.activar_claves_foraneas)
        self.sesiones = sessionmaker(bind=self.motor)
        for modulo in (consultas, ingresos, salidas, suscripciones, vehiculos):
            parche = patch.object(modulo, "sesion_local", self.sesiones)
            parche.start()
            self.addCleanup(parche.stop)
        parche = patch.object(conexion, "motor", self.motor)
        parche.start()
        self.addCleanup(parche.stop)
        conexion.crear_tablas()
        self.fecha = datetime(2026, 11, 29, 10)
        vehiculos.registrar_vehiculo("ABCD12", "Ana", "123456789", None)

    def test_salida_calcula_redondeos_y_minimos_con_las_tarifas_reales(self):
        casos = (
            ("minuto", timedelta(0), 50),
            ("minuto", timedelta(minutes=1), 50),
            ("minuto", timedelta(minutes=1, seconds=1), 100),
            ("diaria", timedelta(0), 5000),
            ("diaria", timedelta(days=1), 5000),
            ("diaria", timedelta(days=1, seconds=1), 10000),
        )
        for modalidad, duracion, esperado in casos:
            with self.subTest(modalidad=modalidad, duracion=duracion):
                ingresos.registrar_ingreso("ABCD12", self.fecha, modalidad)
                salida = servicios.registrar_salida("abcd12", self.fecha + duracion)
                self.assertEqual(salida["monto"], esperado)
                self.assertEqual(consultas.listar_pagos()[0]["monto"], esperado)
                self.assertEqual(consultas.listar_vehiculos_presentes(), [])

    def test_suscripcion_guarda_pago_y_cubre_salida_despues_del_vencimiento(self):
        suscripcion = servicios.contratar_suscripcion("ABCD12", self.fecha)
        self.assertEqual(suscripcion["fecha_termino"], self.fecha + timedelta(days=30))
        self.assertEqual(suscripcion["monto"], 30000)
        ingreso = self.fecha + timedelta(days=29)
        estadia = ingresos.registrar_ingreso("ABCD12", ingreso, "diaria")
        self.assertEqual(estadia["modalidad"], "mensual")
        salida = servicios.registrar_salida("ABCD12", self.fecha + timedelta(days=31))
        self.assertEqual(salida["monto"], 0)
        self.assertIsNone(salida["pago_id"])
        self.assertEqual(len(consultas.listar_pagos()), 1)
        self.assertEqual(consultas.listar_historial_estadias()[0]["monto"], 0)

    def test_error_de_calculo_no_cierra_la_estadia(self):
        ingresos.registrar_ingreso("ABCD12", self.fecha, "minuto")
        with patch("servicios._calcular_importe", side_effect=ValueError("No se pudo calcular")):
            with self.assertRaisesRegex(ValueError, "calcular"):
                servicios.registrar_salida("ABCD12", self.fecha + timedelta(minutes=1))
        self.assertEqual(len(consultas.listar_vehiculos_presentes()), 1)
        self.assertEqual(consultas.listar_pagos(), [])

    def test_error_al_guardar_pago_revierte_la_salida_calculada(self):
        ingresos.registrar_ingreso("ABCD12", self.fecha, "diaria")
        with self.motor.begin() as conexion_prueba:
            conexion_prueba.exec_driver_sql(
                "CREATE TRIGGER rechazar_pago BEFORE INSERT ON pagos "
                "BEGIN SELECT RAISE(ABORT, 'fallo de almacenamiento'); END"
            )
        with self.assertRaisesRegex(ValueError, "guardar"):
            servicios.registrar_salida("ABCD12", self.fecha + timedelta(days=1))
        with self.sesiones() as sesion:
            self.assertIsNone(sesion.scalar(select(Estadia)).fecha_salida)
        self.assertEqual(consultas.listar_pagos(), [])

    def test_salida_anterior_y_repetida_no_generan_pagos_extra(self):
        ingresos.registrar_ingreso("ABCD12", self.fecha, "minuto")
        with self.assertRaisesRegex(ValueError, "anterior"):
            servicios.registrar_salida("ABCD12", self.fecha - timedelta(seconds=1))
        servicios.registrar_salida("ABCD12", self.fecha + timedelta(minutes=2))
        with self.assertRaisesRegex(ValueError, "activa"):
            servicios.registrar_salida("ABCD12", self.fecha + timedelta(minutes=3))
        self.assertEqual([p["monto"] for p in consultas.listar_pagos()], [100])

    def test_main_conecta_las_ocho_pestanas_y_el_flujo_mensual(self):
        ventanas = []

        def crear_ventana(*args, **kwargs):
            ventana = VentanaPrincipal(*args, **kwargs)
            ventana.withdraw()
            ventana.mainloop = lambda: None
            ventanas.append(ventana)
            self.addCleanup(ventana.destroy)
            return ventana

        with patch("main.VentanaPrincipal", side_effect=crear_ventana):
            main.main()
        ventana = ventanas[0]
        self.assertEqual(len(ventana._pestanas.tabs()), 8)
        self.assertEqual(ventana._pestanas.tab(ventana.pantalla_salidas, "state"), "normal")
        with patch("tkinter.messagebox.showinfo"), patch("tkinter.messagebox.showerror") as error:
            suscripcion = ventana.pantalla_suscripciones
            suscripcion._variables["patente"].set("ABCD12")
            suscripcion._variables["fecha"].set("29/11/2026 10:00:00")
            suscripcion.contratar()
            ingreso = ventana.pantalla_ingresos
            ingreso._variables["patente"].set("ABCD12")
            ingreso._variables["fecha"].set("29/11/2026 11:00:00")
            ingreso._variables["modalidad"].set("minuto")
            ingreso.registrar()
            ventana.pantalla_presentes.actualizar_tabla()
            self.assertEqual(len(ventana.pantalla_presentes._tabla.get_children()), 1)
            salida = ventana.pantalla_salidas
            salida._variables["patente"].set("ABCD12")
            salida._variables["fecha"].set("29/11/2026 12:00:00")
            salida.registrar()
            ventana.pantalla_presentes.actualizar_tabla()
            self.assertEqual(ventana.pantalla_presentes._tabla.get_children(), ())
            error.assert_not_called()
        self.assertEqual([p["monto"] for p in consultas.listar_pagos()], [30000])
        self.assertEqual(consultas.listar_historial_estadias()[0]["modalidad"], "mensual")
