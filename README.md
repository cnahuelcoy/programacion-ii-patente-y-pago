# Patente y Pago

Proyecto de Programación II para registrar vehículos, controlar entradas y salidas, contratar suscripciones mensuales y consultar historiales y recaudación. Desarrollado en Python con Tkinter, SQLAlchemy y SQLite.

## Equipo

| Integrante | GitHub | Tareas |
| --- | --- | --- |
| Gonzalo Albornoz | [@galbornoz-uct](https://github.com/galbornoz-uct) | Cobros, vigencia mensual y reportes. |
| Carlos Nahuelcoy | [@cnahuelcoy](https://github.com/cnahuelcoy) | Base de datos, registros, pagos y consultas. |
| Rodrigo Sevilla | [@rsevilla1](https://github.com/rsevilla1) | Ventanas, formularios y conexión con el sistema. |

Entre los tres probamos el programa y preparamos la documentación. Si alguien necesita ayuda, puede pedirla al equipo.

## Instalación y ejecución

Se necesita Python 3.12 o superior con Tkinter. Desde la carpeta del proyecto, en Windows:
V
```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

SQLite viene con Python. La aplicación crea `estacionamiento.db` y conserva los datos al cerrarse. No se necesita activar el entorno para usar estos comandos.

## Tarifas

| Modalidad | Cobro |
| --- | --- |
| Minuto | $50 por minuto iniciado, mínimo uno. |
| Diaria | $5.000 por bloque iniciado de 24 horas, mínimo uno. |
| Mensual | $30.000 por 30 días consecutivos. |

Las tarifas están en `servicios.py`. Una suscripción vigente al ingresar cubre toda esa estadía, aunque venza antes de la salida. Su contratación genera un pago; las estadías cubiertas no generan otro.

## Ejemplo de uso

1. En **Vehículos**, registra `ABCD12`, el responsable y un teléfono o correo. El teléfono admite números y un `+` inicial opcional.
2. En **Ingresos**, escribe la patente, elige minuto o diaria y registra la entrada. Si existe una suscripción vigente, se aplica automáticamente.
3. En **Presentes**, pulsa **Actualizar** para ver los vehículos dentro. En **Salidas**, registra la salida para calcular el cobro y guardar el pago.
4. En **Suscripciones**, puedes contratar la cobertura mensual. En **Estadías**, **Pagos** y **Recaudación**, consulta por patente, modalidad y fechas.

Las fechas de consulta usan `dd/mm/aaaa`: desde se incluye y hasta se excluye. Para consultar un día completo, usa el siguiente como fecha final. Pulsa **Actualizar** para aplicar los filtros.

## Pruebas y datos de ejemplo

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Las pruebas usan bases temporales. Para generar seis vehículos con estadías, suscripciones y pagos de ejemplo, antes de registrar datos:

```powershell
.\.venv\Scripts\python.exe datos_ejemplo.py
```

El generador se niega a sobrescribir una base existente. Las fechas de ejemplo corresponden a noviembre de 2026.

## Organización y documentación

`dominio/` contiene las reglas de cobro; `persistencia/`, los modelos y consultas; `interfaz/`, las pantallas. `servicios.py` conecta los cobros con el registro de operaciones y `reportes.py` procesa la recaudación.

El [UML actualizado](docs/uml/README.md) está disponible en PDF y formato editable. Queda completar el informe con las evidencias de pruebas y preparar el ZIP para Blackboard. El repositorio compartido es [programacion-ii-patente-y-pago](https://github.com/cnahuelcoy/programacion-ii-patente-y-pago).
