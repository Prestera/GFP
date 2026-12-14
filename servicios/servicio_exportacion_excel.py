
from datetime import date
from io import BytesIO

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

from models.gasto import Gasto
from models.ingreso import Ingreso
from servicios.servicio_financiero import ServicioFinanciero


class ServicioExportacionExcel:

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

        libro = Workbook()

        # HOJA RESUMEN
        hoja = libro.active
        hoja.title = "Resumen"

        hoja.append(["RESUMEN FINANCIERO"])
        hoja.merge_cells("A1:B1")
        
        hoja.append(["Período", f"{mes:02d}/{año}"])
        hoja.append([])
        hoja.append(["Concepto", "Importe"])
        hoja.append(["Total ingresos", total_ingresos])
        hoja.append(["Total gastos", total_gastos])
        hoja.append(["Balance", balance])

        hoja.append([])
        hoja.append(["INGRESOS POR CATEGORÍA"])
        hoja.append(["Categoría", "Importe"])

        for categoria, total in ingresos_categoria.items():
            hoja.append([categoria, float(total)])

        hoja.append([])
        hoja.append(["GASTOS POR CATEGORÍA"])
        hoja.append(["Categoría", "Importe"])

        for categoria, total in gastos_categoria.items():
            hoja.append([categoria, float(total)])

        # HOJA INGRESOS
        hoja_ingresos = libro.create_sheet("Ingresos")

        hoja_ingresos.append([
            "Fecha",
            "Descripción",
            "Categoría",
            "Monto"
        ])

        for ingreso in ingresos:
            hoja_ingresos.append([
                ingreso.fecha,
                ingreso.descripcion,
                ingreso.categoria.nombre,
                float(ingreso.monto)
            ])

        # HOJA GASTOS
        hoja_gastos = libro.create_sheet("Gastos")

        hoja_gastos.append([
            "Fecha",
            "Descripción",
            "Categoría",
            "Monto"
        ])

        for gasto in gastos:
            hoja_gastos.append([
                gasto.fecha,
                gasto.descripcion,
                gasto.categoria.nombre,
                float(gasto.monto)
            ])

        # HOJA EVOLUCIÓN ANUAL
        hoja_evolucion = libro.create_sheet("Evolución anual")

        hoja_evolucion.append([
            "Mes",
            "Ingresos",
            "Gastos",
            "Balance"
        ])

        for dato in evolucion:

            ingresos_mes = float(dato["ingresos"])
            gastos_mes = float(dato["gastos"])

            hoja_evolucion.append([
                dato["mes"],
                ingresos_mes,
                gastos_mes,
                ingresos_mes - gastos_mes
            ])

        # ESTILOS
        color_azul = "1F4E78"

        estilo_encabezado = PatternFill(
            start_color=color_azul,
            end_color=color_azul,
            fill_type="solid"
        )

        fuente_encabezado = Font(
            bold=True,
            color="FFFFFF"
        )

        formato_moneda = '$ #,##0.00'

        # FORMATO GENERAL DE LAS HOJAS
        for hoja_actual in libro.worksheets:

            hoja_actual.freeze_panes = "A2"

            # Encabezado de cada hoja
            for celda in hoja_actual[1]:

                celda.font = fuente_encabezado
                celda.fill = estilo_encabezado

                celda.alignment = Alignment(
                    horizontal="center"
                )

            # Ajustar ancho de columnas
            for columna in hoja_actual.columns:

                letra = get_column_letter(
                    columna[0].column
                )

                ancho = max(
                    len(str(celda.value or ""))
                    for celda in columna
                )

                hoja_actual.column_dimensions[letra].width = min(
                    ancho + 4, 40
                )

            # Formato de fechas
            for fila in hoja_actual.iter_rows():

                for celda in fila:

                    if isinstance(celda.value, date):
                        celda.number_format = "DD/MM/YYYY"

        # FORMATO HOJA RESUMEN

        # Título principal
        hoja["A1"].font = Font(
            bold=True,
            size=16,
            color="FFFFFF"
        )

        hoja["A1"].fill = estilo_encabezado

        # Encabezado del resumen financiero
        for celda in hoja[4]:

            celda.font = fuente_encabezado
            celda.fill = estilo_encabezado

            celda.alignment = Alignment(
                horizontal="center"
            )

        # Importes del resumen
        for fila in range(5, 8):

            hoja.cell(
                fila, 2
            ).number_format = formato_moneda

        # Formato de las tablas por categoría
        for fila in range(1, hoja.max_row + 1):

            valor = hoja.cell(fila, 1).value

            # Títulos de las secciones
            if valor in (
                "INGRESOS POR CATEGORÍA",
                "GASTOS POR CATEGORÍA"
            ):

                hoja.cell(fila, 1).font = Font(
                    bold=True,
                    color="FFFFFF"
                )

                hoja.cell(fila, 1).fill = estilo_encabezado

                # Encabezados de las columnas
                for celda in hoja[fila + 1]:

                    celda.font = fuente_encabezado
                    celda.fill = estilo_encabezado

                    celda.alignment = Alignment(
                        horizontal="center"
                    )

            # Formato monetario de las categorías
            if isinstance(hoja.cell(fila, 2).value, (int, float)):

                if fila >= 10:
                    hoja.cell(
                        fila, 2
                    ).number_format = formato_moneda

        # FORMATO HOJAS INGRESOS Y GASTOS
        for nombre_hoja in ["Ingresos", "Gastos"]:

            hoja_actual = libro[nombre_hoja]

            for fila in range(2, hoja_actual.max_row + 1):

                hoja_actual.cell(
                    fila, 4
                ).number_format = formato_moneda

            hoja_actual.auto_filter.ref = hoja_actual.dimensions

        # FORMATO EVOLUCIÓN ANUAL
        for fila in range(2, hoja_evolucion.max_row + 1):

            for columna in range(2, 5):

                hoja_evolucion.cell(
                    fila, columna
                ).number_format = formato_moneda

        # GENERAR ARCHIVO
        archivo = BytesIO()

        libro.save(archivo)

        archivo.seek(0)

        return archivo

    @staticmethod
    def _primer_dia_mes_siguiente(año, mes):

        if mes == 12:
            return date(año + 1, 1, 1)

        return date(año, mes + 1, 1)
