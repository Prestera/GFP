
from datetime import date
from io import BytesIO
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.lib.units import cm

from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)
from reportlab.graphics.shapes import Drawing, String, Circle, Rect
from reportlab.graphics.charts.piecharts import Pie

from models.gasto import Gasto
from models.ingreso import Ingreso
from servicios.servicio_financiero import ServicioFinanciero


class ServicioExportacionPDF:

    COLOR_AZUL = colors.HexColor("#1F4E78")
    COLOR_AZUL_CLARO = colors.HexColor("#D9EAF7")
    COLOR_GRIS = colors.HexColor("#F2F2F2")
    COLOR_TEXTO = colors.HexColor("#333333")
    COLOR_VERDE = colors.HexColor("#198754")
    COLOR_ROJO = colors.HexColor("#DC3545")

    def generar(self, usuario_id, año, mes):

        servicio = ServicioFinanciero()

        gastos = Gasto.query.filter_by(
            usuario_id=usuario_id
        ).filter(
            Gasto.fecha >= date(año, mes, 1),
            Gasto.fecha < self._primer_dia_mes_siguiente(año, mes)
        ).order_by(Gasto.fecha).all()

        ingresos = Ingreso.query.filter_by(
            usuario_id=usuario_id
        ).filter(
            Ingreso.fecha >= date(año, mes, 1),
            Ingreso.fecha < self._primer_dia_mes_siguiente(año, mes)
        ).order_by(Ingreso.fecha).all()

        total_gastos = sum(float(gasto.monto) for gasto in gastos)
        total_ingresos = sum(float(ingreso.monto) for ingreso in ingresos)

        balance = total_ingresos - total_gastos

        gastos_categoria = servicio.gastos_por_mes(
            usuario_id, año, mes
        )

        ingresos_categoria = servicio.ingresos_por_mes(
            usuario_id, año, mes
        )

        evolucion = servicio.evolucion_anual(
            usuario_id, año
        )

        archivo = BytesIO()

        documento = SimpleDocTemplate(
            archivo,
            pagesize=landscape(A4),
            rightMargin=1.5 * cm,
            leftMargin=1.5 * cm,
            topMargin=1.5 * cm,
            bottomMargin=1.8 * cm
        )

        # ESTILOS
        estilos = getSampleStyleSheet()

        estilo_titulo = ParagraphStyle(
            "TituloPersonalizado",
            parent=estilos["Title"],
            fontName="Helvetica-Bold",
            fontSize=22,
            leading=26,
            textColor=self.COLOR_AZUL,
            alignment=TA_CENTER,
            spaceAfter=8
        )

        estilo_periodo = ParagraphStyle(
            "Periodo",
            parent=estilos["Normal"],
            fontSize=12,
            textColor=self.COLOR_TEXTO,
            alignment=TA_CENTER,
            spaceAfter=5
        )

        estilo_fecha = ParagraphStyle(
            "FechaGeneracion",
            parent=estilos["Normal"],
            fontSize=8,
            textColor=colors.grey,
            alignment=TA_CENTER
        )

        estilo_seccion = ParagraphStyle(
            "Seccion",
            parent=estilos["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=12,
            leading=15,
            textColor=self.COLOR_AZUL,
            spaceBefore=12,
            spaceAfter=8,
            keepWithNext=True
        )

        estilo_celda = ParagraphStyle(
            "Celda",
            parent=estilos["Normal"],
            fontSize=8,
            leading=10,
            textColor=self.COLOR_TEXTO
        )

        elementos = []

        # ENCABEZADO
        elementos.append(
            Paragraph(
                "RESUMEN FINANCIERO",
                estilo_titulo
            )
        )

        elementos.append(
            Paragraph(
                f"Período: {mes:02d}/{año}",
                estilo_periodo
            )
        )

        elementos.append(
            Paragraph(
                f"Fecha de generación: {date.today().strftime('%d/%m/%Y')}",
                estilo_fecha
            )
        )

        elementos.append(Spacer(1, 20))

        # RESUMEN DEL PERÍODO
        elementos.append(
            Paragraph(
                "Resumen del período",
                estilo_seccion
            )
        )

        datos_resumen = [
            ["Concepto", "Importe"],
            ["Total de ingresos", self._moneda(total_ingresos)],
            ["Total de gastos", self._moneda(total_gastos)],
            ["Balance", self._moneda(balance)]
        ]

        elementos.append(
            self._crear_tabla(
                datos_resumen,
                col_widths=[13 * cm, 13 * cm],
                destacar_ultima=True,
                balance=balance
            )
        )

        elementos.append(Spacer(1, 12))

        # INGRESOS POR CATEGORÍA
        elementos.append(
            Paragraph(
                "Ingresos por categoría",
                estilo_seccion
            )
        )

        datos_ingresos = [
            ["Categoría", "Importe"]
        ]

        for categoria, total in ingresos_categoria.items():

            datos_ingresos.append([
                categoria,
                self._moneda(total)
            ])

        if len(datos_ingresos) == 1:

            datos_ingresos.append([
                "Sin movimientos",
                "-"
            ])

        elementos.append(
            self._crear_tabla(
                datos_ingresos,
                col_widths=[19 * cm, 7 * cm]
            )
        )

        elementos.append(Spacer(1, 12))

        # GASTOS POR CATEGORÍA
        elementos.append(
            Paragraph(
                "Gastos por categoría",
                estilo_seccion
            )
        )

        datos_gastos = [
            ["Categoría", "Importe"]
        ]

        for categoria, total in gastos_categoria.items():

            datos_gastos.append([
                categoria,
                self._moneda(total)
            ])

        if len(datos_gastos) == 1:

            datos_gastos.append([
                "Sin movimientos",
                "-"
            ])

        elementos.append(
            self._crear_tabla(
                datos_gastos,
                col_widths=[19 * cm, 7 * cm]
            )
        )

        elementos.append(Spacer(1, 8))

        # GRÁFICOS DE DONA: INGRESOS Y GASTOS POR CATEGORÍA
        grafico_ingresos = self._crear_grafico_dona(
            "Ingresos por categoría",
            ingresos_categoria
        )

        grafico_gastos = self._crear_grafico_dona(
            "Gastos por categoría",
            gastos_categoria
        )

        tabla_graficos = Table(
            [[grafico_ingresos, grafico_gastos]],
            colWidths=[13.2 * cm, 13.2 * cm],
            hAlign="LEFT"
        )

        tabla_graficos.setStyle(
            TableStyle([
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("LEFTPADDING", (0, 0), (-1, -1), 3),
                ("RIGHTPADDING", (0, 0), (-1, -1), 3),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                ("NOSPLIT", (0, 0), (-1, -1)),
            ])
        )

        elementos.append(tabla_graficos)
        elementos.append(Spacer(1, 12))

        # DETALLE DE INGRESOS
        elementos.append(
            Paragraph(
                "Detalle de ingresos",
                estilo_seccion
            )
        )

        datos_detalle_ingresos = [
            ["Fecha", "Descripción", "Categoría", "Monto"]
        ]

        for ingreso in ingresos:

            datos_detalle_ingresos.append([
                ingreso.fecha.strftime("%d/%m/%Y"),
                Paragraph(
                    escape(ingreso.descripcion or ""),
                    estilo_celda
                ),
                Paragraph(
                    escape(ingreso.categoria.nombre),
                    estilo_celda
                ),
                self._moneda(ingreso.monto)
            ])

        if len(datos_detalle_ingresos) == 1:

            datos_detalle_ingresos.append([
                "-",
                "Sin movimientos",
                "-",
                "-"
            ])

        elementos.append(
            self._crear_tabla(
                datos_detalle_ingresos,
                col_widths=[
                    3.5 * cm,
                    11 * cm,
                    7 * cm,
                    4.5 * cm
                ],
                alineaciones=[
                    "CENTER",
                    "LEFT",
                    "LEFT",
                    "RIGHT"
                ]
            )
        )

        elementos.append(Spacer(1, 12))

        # DETALLE DE GASTOS
        elementos.append(
            Paragraph(
                "Detalle de gastos",
                estilo_seccion
            )
        )

        datos_detalle_gastos = [
            ["Fecha", "Descripción", "Categoría", "Monto"]
        ]

        for gasto in gastos:

            datos_detalle_gastos.append([
                gasto.fecha.strftime("%d/%m/%Y"),
                Paragraph(
                    escape(gasto.descripcion or ""),
                    estilo_celda
                ),
                Paragraph(
                    escape(gasto.categoria.nombre),
                    estilo_celda
                ),
                self._moneda(gasto.monto)
            ])

        if len(datos_detalle_gastos) == 1:

            datos_detalle_gastos.append([
                "-",
                "Sin movimientos",
                "-",
                "-"
            ])

        elementos.append(
            self._crear_tabla(
                datos_detalle_gastos,
                col_widths=[
                    3.5 * cm,
                    11 * cm,
                    7 * cm,
                    4.5 * cm
                ],
                alineaciones=[
                    "CENTER",
                    "LEFT",
                    "LEFT",
                    "RIGHT"
                ]
            )
        )

        elementos.append(Spacer(1, 12))

        # EVOLUCIÓN ANUAL
        elementos.append(
            Paragraph(
                f"Evolución financiera anual {año}",
                estilo_seccion
            )
        )

        datos_evolucion = [
            ["Mes", "Ingresos", "Gastos", "Balance"]
        ]

        for dato in evolucion:

            ingresos_mes = float(dato["ingresos"])
            gastos_mes = float(dato["gastos"])

            datos_evolucion.append([
                dato["mes"],
                self._moneda(ingresos_mes),
                self._moneda(gastos_mes),
                self._moneda(ingresos_mes - gastos_mes)
            ])

        elementos.append(
            self._crear_tabla(
                datos_evolucion,
                col_widths=[
                    6.5 * cm,
                    6.5 * cm,
                    6.5 * cm,
                    6.5 * cm
                ],
                alineaciones=[
                    "LEFT",
                    "RIGHT",
                    "RIGHT",
                    "RIGHT"
                ]
            )
        )

        # GENERAR DOCUMENTO
        documento.build(
            elementos,
            onFirstPage=self._pie_pagina,
            onLaterPages=self._pie_pagina
        )

        archivo.seek(0)

        return archivo

    @classmethod
    def _crear_grafico_dona(cls, titulo, datos):

        dibujo = Drawing(360, 190)

        dibujo.add(
            String(
                180, 175, titulo,
                fontName="Helvetica-Bold",
                fontSize=11,
                textAnchor="middle",
                fillColor=cls.COLOR_AZUL
            )
        )

        valores_validos = [
            (str(categoria), float(valor))
            for categoria, valor in datos.items()
            if float(valor) > 0
        ]

        if not valores_validos:
            dibujo.add(
                String(
                    180, 90, "Sin movimientos",
                    fontName="Helvetica",
                    fontSize=10,
                    textAnchor="middle",
                    fillColor=colors.grey
                )
            )
            return dibujo

        datos_ordenados = sorted(
            valores_validos,
            key=lambda item: item[1],
            reverse=True
        )

        if len(datos_ordenados) > 7:
            principales = datos_ordenados[:6]
            restantes = datos_ordenados[6:]
            total_otros = sum(valor for _, valor in restantes)
            datos_ordenados = principales + [("Otros", total_otros)]

        categorias = [categoria for categoria, _ in datos_ordenados]
        valores = [valor for _, valor in datos_ordenados]
        total = sum(valores)

        paleta = [
            colors.HexColor("#1F4E78"),
            colors.HexColor("#198754"),
            colors.HexColor("#DC3545"),
            colors.HexColor("#F4B942"),
            colors.HexColor("#7952B3"),
            colors.HexColor("#20A4A8"),
            colors.HexColor("#E07A5F"),
        ]

        grafico = Pie()
        grafico.x = 15
        grafico.y = 25
        grafico.width = 130
        grafico.height = 130
        grafico.data = valores
        grafico.labels = []
        grafico.slices.strokeColor = colors.white
        grafico.slices.strokeWidth = 1

        for i in range(len(valores)):
            grafico.slices[i].fillColor = paleta[i % len(paleta)]

        dibujo.add(grafico)

        # Círculo blanco central para obtener el efecto de dona.
        dibujo.add(
            Circle(
                80, 90, 38,
                fillColor=colors.white,
                strokeColor=colors.white
            )
        )

        dibujo.add(
            String(
                80, 94, "TOTAL",
                fontName="Helvetica",
                fontSize=7,
                textAnchor="middle",
                fillColor=colors.grey
            )
        )

        dibujo.add(
            String(
                80, 81, cls._moneda(total),
                fontName="Helvetica-Bold",
                fontSize=9,
                textAnchor="middle",
                fillColor=cls.COLOR_TEXTO
            )
        )

        for i, (categoria, valor) in enumerate(zip(categorias, valores)):
            y = 145 - (i * 19)
            porcentaje = valor / total * 100

            dibujo.add(
                Rect(
                    165, y - 2, 8, 8,
                    fillColor=paleta[i % len(paleta)],
                    strokeColor=None
                )
            )

            dibujo.add(
                String(
                    180, y, f"{categoria[:19]}: {porcentaje:.1f}%",
                    fontName="Helvetica",
                    fontSize=8,
                    fillColor=cls.COLOR_TEXTO
                )
            )

        return dibujo

    @classmethod
    def _crear_tabla(
        cls,
        datos,
        col_widths=None,
        alineaciones=None,
        destacar_ultima=False,
        balance=0
    ):

        tabla = Table(
            datos,
            colWidths=col_widths,
            repeatRows=1,
            hAlign="LEFT"
        )

        estilos = [
            # ENCABEZADO
            (
                "BACKGROUND",
                (0, 0),
                (-1, 0),
                cls.COLOR_AZUL
            ),

            (
                "TEXTCOLOR",
                (0, 0),
                (-1, 0),
                colors.white
            ),

            (
                "FONTNAME",
                (0, 0),
                (-1, 0),
                "Helvetica-Bold"
            ),

            # CUERPO
            (
                "FONTNAME",
                (0, 1),
                (-1, -1),
                "Helvetica"
            ),

            (
                "FONTSIZE",
                (0, 0),
                (-1, -1),
                8
            ),

            (
                "TEXTCOLOR",
                (0, 1),
                (-1, -1),
                cls.COLOR_TEXTO
            ),

            # BORDES Y ESPACIADO
            (
                "GRID",
                (0, 0),
                (-1, -1),
                0.4,
                colors.HexColor("#D0D0D0")
            ),

            (
                "PADDING",
                (0, 0),
                (-1, -1),
                7
            ),

            (
                "VALIGN",
                (0, 0),
                (-1, -1),
                "MIDDLE"
            ),

            # FILAS ALTERNADAS
            (
                "ROWBACKGROUNDS",
                (0, 1),
                (-1, -1),
                [
                    colors.white,
                    cls.COLOR_GRIS
                ]
            )
        ]

        # ALINEACIÓN DE COLUMNAS
        if alineaciones:

            for columna, alineacion in enumerate(alineaciones):

                estilos.append((
                    "ALIGN",
                    (columna, 1),
                    (columna, -1),
                    alineacion
                ))

        else:

            estilos.append((
                "ALIGN",
                (1, 0),
                (-1, -1),
                "RIGHT"
            ))

        # DESTACAR BALANCE DEL RESUMEN
        if destacar_ultima:

            color_balance = (
                cls.COLOR_VERDE
                if balance >= 0
                else cls.COLOR_ROJO
            )

            estilos.extend([
                (
                    "BACKGROUND",
                    (0, -1),
                    (-1, -1),
                    cls.COLOR_AZUL_CLARO
                ),

                (
                    "FONTNAME",
                    (0, -1),
                    (-1, -1),
                    "Helvetica-Bold"
                ),

                (
                    "TEXTCOLOR",
                    (1, -1),
                    (1, -1),
                    color_balance
                )
            ])

        tabla.setStyle(TableStyle(estilos))

        return tabla

    @staticmethod
    def _moneda(valor):

        valor = f"{float(valor):,.2f}"
        valor = valor.replace(",", "X")
        valor = valor.replace(".", ",")
        valor = valor.replace("X", ".")

        return f"$ {valor}"

    @staticmethod
    def _pie_pagina(canvas, documento):

        canvas.saveState()

        ancho, alto = landscape(A4)

        canvas.setStrokeColor(
            colors.HexColor("#D0D0D0")
        )

        canvas.setLineWidth(0.5)

        canvas.line(
            1.5 * cm,
            1.2 * cm,
            ancho - 1.5 * cm,
            1.2 * cm
        )

        canvas.setFont("Helvetica", 8)

        canvas.setFillColor(colors.grey)

        canvas.drawString(
            1.5 * cm,
            0.8 * cm,
            "Gestion Financiera | Informe financiero"
        )

        canvas.drawRightString(
            ancho - 1.5 * cm,
            0.8 * cm,
            f"Página {documento.page}"
        )

        canvas.restoreState()

    @staticmethod
    def _primer_dia_mes_siguiente(año, mes):

        if mes == 12:
            return date(año + 1, 1, 1)

        return date(año, mes + 1, 1)
