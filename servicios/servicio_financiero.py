from datetime import date
from dateutil.relativedelta import relativedelta
from models.gasto import Gasto
from models.ingreso import Ingreso
from models.categoria import Categoria
from models import db


class ServicioFinanciero:

    def total_gastos(self, usuario_id):
        total = db.session.query(
            db.func.sum(Gasto.monto)
        ).filter_by(
            usuario_id=usuario_id
        ).scalar()

        return total or 0

    def total_ingresos(self, usuario_id):
        total = db.session.query(
            db.func.sum(Ingreso.monto)
        ).filter_by(
            usuario_id=usuario_id
        ).scalar()

        return total or 0

    def balance(self, usuario_id):
        total_ingresos = self.total_ingresos(usuario_id)
        total_gastos = self.total_gastos(usuario_id)

        return total_ingresos - total_gastos

    def balance_por_mes(self, usuario_id, año, mes):
        ingresos = self.ingresos_por_mes(
            usuario_id,
            año,
            mes
        )
        gastos = self.gastos_por_mes(
            usuario_id,
            año,
            mes
        )
        total_ingresos = sum(ingresos.values())
        total_gastos = sum(gastos.values())

        return total_ingresos - total_gastos

    def gastos_por_categoria(self, usuario_id):
        resultados = db.session.query(
            Categoria.nombre,
            db.func.sum(Gasto.monto)
        ).join(
            Categoria,
            Gasto.categoria_id == Categoria.id_categoria
        ).filter(
            Gasto.usuario_id == usuario_id
        ).group_by(
            Categoria.nombre
        ).all()

        return {
            categoria: total
            for categoria, total in resultados
        }

    def gastos_por_mes(self, usuario_id, año, mes):
        fecha_inicio = date(año, mes, 1)
        fecha_fin = fecha_inicio + relativedelta(months=1)

        resultados = db.session.query(
            Categoria.nombre,
            db.func.sum(Gasto.monto)
        ).join(
            Categoria,
            Gasto.categoria_id == Categoria.id_categoria
        ).filter(
            Gasto.usuario_id == usuario_id,
            Gasto.fecha >= fecha_inicio,
            Gasto.fecha < fecha_fin
        ).group_by(
            Categoria.nombre
        ).all()

        return {
            categoria: total
            for categoria, total in resultados
        }

    def ingresos_por_categoria(self, usuario_id):
        resultados = db.session.query(
            Categoria.nombre,
            db.func.sum(Ingreso.monto)
        ).join(
            Categoria,
            Ingreso.categoria_id == Categoria.id_categoria
        ).filter(
            Ingreso.usuario_id == usuario_id
        ).group_by(
            Categoria.nombre
        ).all()

        return {
            categoria: total
            for categoria, total in resultados
        }

    def ingresos_por_mes(self, usuario_id, año, mes):
        fecha_inicio = date(año, mes, 1)
        fecha_fin = fecha_inicio + relativedelta(months=1)

        resultados = db.session.query(
            Categoria.nombre,
            db.func.sum(Ingreso.monto)
        ).join(
            Categoria,
            Ingreso.categoria_id == Categoria.id_categoria
        ).filter(
            Ingreso.usuario_id == usuario_id,
            Ingreso.fecha >= fecha_inicio,
            Ingreso.fecha < fecha_fin
        ).group_by(
            Categoria.nombre
        ).all()

        return {
            categoria: total
            for categoria, total in resultados
        }
    def evolucion_anual(self, usuario_id, año):
        meses = [
            "Enero","Febrero" ,"Marzo", "Abril", "Mayo",
            "Junio", "Julio", "Agosto", "Septiembre",
            "Octubre", "Noviembre", "Diciembre"
        ]

        fecha_inicio = date(año, 1, 1)
        fecha_fin = date(año + 1, 1, 1)

    # Consultar ingresos agrupados por mes
        resultados_ingresos = db.session.query(
            db.extract("month", Ingreso.fecha).label("mes"),
            db.func.sum(Ingreso.monto)
        ).filter(
            Ingreso.usuario_id == usuario_id,
            Ingreso.fecha >= fecha_inicio,
            Ingreso.fecha < fecha_fin
        ).group_by(
            db.extract("month", Ingreso.fecha)
        ).all()

    # Consultar gastos agrupados por mes
        resultados_gastos = db.session.query(
            db.extract("month", Gasto.fecha).label("mes"),
            db.func.sum(Gasto.monto)
        ).filter(
            Gasto.usuario_id == usuario_id,
            Gasto.fecha >= fecha_inicio,
            Gasto.fecha < fecha_fin
        ).group_by(
            db.extract("month", Gasto.fecha)
        ).all()
    # Convertir resultados en diccionarios
        ingresos_por_mes = {
            int(mes): total
            for mes, total in resultados_ingresos
        }
        gastos_por_mes = {
            int(mes): total
            for mes, total in resultados_gastos
        }
        resultado = []

        for numero_mes in range(1, 13):
            resultado.append({
                "mes": meses[numero_mes - 1],
                "ingresos": ingresos_por_mes.get(numero_mes, 0),
                "gastos": gastos_por_mes.get(numero_mes, 0)
            })

        return resultado

    def gastos_por_rango(self, usuario_id, desde, hasta):
        resultados = db.session.query(
            Categoria.nombre,
            db.func.sum(Gasto.monto)
        ).join(
            Categoria,
            Gasto.categoria_id == Categoria.id_categoria
        ).filter(
            Gasto.usuario_id == usuario_id,
            Gasto.fecha >= desde,
            Gasto.fecha <= hasta
        ).group_by(
            Categoria.nombre
        ).all()

        return {
            categoria: total
            for categoria, total in resultados
        }

    def ingresos_por_rango(self, usuario_id, desde, hasta):
        resultados = db.session.query(
            Categoria.nombre,
            db.func.sum(Ingreso.monto)
        ).join(
            Categoria,
            Ingreso.categoria_id == Categoria.id_categoria
        ).filter(
            Ingreso.usuario_id == usuario_id,
            Ingreso.fecha >= desde,
            Ingreso.fecha <= hasta
        ).group_by(
            Categoria.nombre
        ).all()

        return {
            categoria: total
            for categoria, total in resultados
        }
    def balance_por_rango(self, usuario_id, desde, hasta):
        ingresos = self.ingresos_por_rango(
            usuario_id,
            desde,
            hasta
        )
        gastos = self.gastos_por_rango(
            usuario_id,
            desde,
            hasta
        )
        total_ingresos = sum(ingresos.values())
        total_gastos = sum(gastos.values())

        return total_ingresos - total_gastos
    
    def _comparar_categorias(self, actual, anterior):
       categorias = set(actual.keys()) | set(anterior.keys())

       resultado = []

       for categoria in categorias:
           monto_actual = actual.get(categoria, 0)
           monto_anterior = anterior.get(categoria, 0)

           if monto_anterior == 0 and monto_actual > 0:
               variacion = None
               estado = "nuevo"

           elif monto_anterior == 0 and monto_actual == 0:
               variacion = 0
               estado = "igual"

           else:
               variacion = (
                   (monto_actual - monto_anterior)
                   / monto_anterior
               ) * 100

               if variacion > 0:
                   estado = "aumento"
               elif variacion < 0:
                   estado = "disminucion"
               else:
                   estado = "igual"

           resultado.append({
               "categoria": categoria,
               "monto_actual": monto_actual,
               "monto_anterior": monto_anterior,
               "variacion_porcentual": variacion,
               "estado": estado
           })

       return resultado
   
    def comparar_gastos_mes_anterior(self, usuario_id, año, mes):
        fecha_actual = date(año, mes, 1)

        fecha_anterior = fecha_actual - relativedelta(months=1)

        gastos_actuales = self.gastos_por_mes(
            usuario_id,
            año,
            mes
        )

        gastos_anterior = self.gastos_por_mes(
            usuario_id,
            fecha_anterior.year,
            fecha_anterior.month
        )

        return self._comparar_categorias(
            gastos_actuales,
            gastos_anterior
        )
        
    def comparar_ingresos_mes_anterior(self, usuario_id, año, mes):
        fecha_actual = date(año, mes, 1)
    
        fecha_anterior = fecha_actual - relativedelta(months=1)
    
        ingresos_actuales = self.ingresos_por_mes(
            usuario_id,
            año,
            mes
        )
    
        ingresos_anterior = self.ingresos_por_mes(
            usuario_id,
            fecha_anterior.year,
            fecha_anterior.month
        )
    
        return self._comparar_categorias(
            ingresos_actuales,
            ingresos_anterior
        )

    def gastos_por_dia_semana(self, usuario_id, año, mes):

       gastos = Gasto.query.filter_by(
           usuario_id=usuario_id
       ).all()

       resultado = {
           "semana": {
               "total": 0,
               "cantidad": 0,
               "movimientos": []
           },
           "fin_de_semana": {
               "total": 0,
               "cantidad": 0,
               "movimientos": []
           }
       }

       for gasto in gastos:

           if gasto.fecha.year == año and gasto.fecha.month == mes:

               # weekday():
               # 0 = lunes
               # 1 = martes
               # ...
               # 5 = sábado
               # 6 = domingo

               if gasto.fecha.weekday() < 5:

                   grupo = "semana"

               else:

                   grupo = "fin_de_semana"

               resultado[grupo]["total"] += gasto.monto

               resultado[grupo]["cantidad"] += 1

               resultado[grupo]["movimientos"].append(gasto)

       return resultado        
   
    def gastos_menores_a_monto(self, usuario_id, año, mes, limite):

        fecha_inicio = date(año, mes, 1)
        fecha_fin = fecha_inicio + relativedelta(months=1)

        # Obtener gastos menores al límite
        movimientos = Gasto.query.filter(
            Gasto.usuario_id == usuario_id,
            Gasto.fecha >= fecha_inicio,
            Gasto.fecha < fecha_fin,
            Gasto.monto < limite
        ).all()

        # Total acumulado de gastos menores
        total_menores = sum(
            gasto.monto for gasto in movimientos
        )

        # Total de gastos del mes
        total_mes = db.session.query(
            db.func.sum(Gasto.monto)
        ).filter(
            Gasto.usuario_id == usuario_id,
            Gasto.fecha >= fecha_inicio,
            Gasto.fecha < fecha_fin
        ).scalar() or 0

        # Cantidad de movimientos
        cantidad = len(movimientos)

        # Porcentaje sobre el total mensual
        if total_mes > 0:
            porcentaje = (total_menores / total_mes) * 100
        else:
            porcentaje = 0

        # Promedio por movimiento
        if cantidad > 0:
            promedio = total_menores / cantidad
        else:
            promedio = 0

        return {
            "movimientos": movimientos,
            "cantidad": cantidad,
            "total": total_menores,
            "porcentaje": porcentaje,
            "promedio": promedio
        }
        
    def frecuencia_gastos_por_categoria(
        self,
        usuario_id,
        año,
        mes
    ):

        fecha_inicio = date(año, mes, 1)
        fecha_fin = fecha_inicio + relativedelta(months=1)

        # Obtener cantidad y total de gastos por categoría
        resultados = db.session.query(
            Categoria.nombre,
            db.func.count(Gasto.id_gasto),
            db.func.sum(Gasto.monto)
        ).join(
            Gasto,
            Categoria.id_categoria == Gasto.categoria_id
        ).filter(
            Gasto.usuario_id == usuario_id,
            Gasto.fecha >= fecha_inicio,
            Gasto.fecha < fecha_fin
        ).group_by(
            Categoria.nombre
        ).all()

        # Total de gastos del mes
        total_mes = db.session.query(
            db.func.sum(Gasto.monto)
        ).filter(
            Gasto.usuario_id == usuario_id,
            Gasto.fecha >= fecha_inicio,
            Gasto.fecha < fecha_fin
        ).scalar() or 0

        resultado = {}

        for nombre, cantidad, total in resultados:

            total = total or 0

            if total_mes > 0:
                porcentaje = (total / total_mes) * 100
            else:
                porcentaje = 0

            resultado[nombre] = {
                "cantidad": cantidad,
                "total": total,
                "porcentaje": porcentaje
            }

        return resultado    