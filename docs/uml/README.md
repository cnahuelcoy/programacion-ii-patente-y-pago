# Diagrama de clases

[PDF de cuatro páginas](../../output/pdf/uml-clases.pdf): cobros, modelos ORM, interfaz y consultas.
Actualizado el 29/11/2026 sobre `main` (`b823c66`) y la integración de la rama `cnahuelcoy`. Incluye las 16 clases del sistema.

Fuentes Mermaid editables y versiones SVG:

- [Cobros](01-cobros.mmd) · [SVG](01-cobros.svg)
- [Modelos](02-modelos.mmd) · [SVG](02-modelos.svg)
- [Interfaz](03-interfaz.mmd) · [SVG](03-interfaz.svg)
- [Consultas](04-consultas.mmd) · [SVG](04-consultas.svg)

`+` indica público, `-` privado y `#` uso interno por convención Python.
La propiedad `tarifa` tiene getter y setter; las clases de SQLAlchemy mantienen atributos públicos.
Un pago tiene exactamente un origen: estadía o suscripción. Las multiplicidades del diagrama
describen el modelo ORM; la contratación y su pago se confirman juntos en la persistencia.

Las reglas de suscripción, consultas, registros y reportes implementados como funciones
se conservan como módulos: no se representan como clases inexistentes.
