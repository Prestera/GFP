from repositorios.repositorioGenericos import RepositorioGenerico
from dateutil.relativedelta import relativedelta
from models.gasto import Gasto
from models import db
from uuid import uuid4


class ServicioGasto:

    def __init__(self):
        self.__repositorio = RepositorioGenerico(Gasto)

    def crear(self, datos):

        datos = datos.copy()
        cantidad_meses = datos.pop("cantidad_meses", 1)
        fecha_inicial = datos["fecha"]

        registros = []

        id_repeticion = str(uuid4()) if cantidad_meses > 1 else None

        try:

            for numero_mes in range(cantidad_meses):

                datos_gasto = datos.copy()

                datos_gasto["fecha"] = (
                    fecha_inicial + relativedelta(months=numero_mes)
                )

                datos_gasto["id_repeticion"] = id_repeticion

                gasto = self.__repositorio.crear(
                    datos_gasto,
                    confirmar=False
                )

                registros.append(gasto)

            db.session.commit()

        except Exception:
            db.session.rollback()
            raise

        return registros

    def listar_por_usuario(self, usuario_id):

        return self.__repositorio.listar_por({
            "usuario_id": usuario_id
        })

    def obtener_por_usuario(self, id_gasto, usuario_id):

        gastos = self.__repositorio.listar_por({
            "id_gasto": id_gasto,
            "usuario_id": usuario_id
        })

        if not gastos:
            raise ValueError("No existe el gasto para este usuario")

        return gastos[0]

    def actualizar(self, id_gasto, usuario_id, datos):

        gasto = self.obtener_por_usuario(id_gasto, usuario_id)

        # Gasto individual
        if not gasto.id_repeticion:

            for campo, valor in datos.items():
                setattr(gasto, campo, valor)

            db.session.commit()

            return gasto

        # Guardamos la fecha original
        fecha_original = gasto.fecha
        fecha_nueva = datos.get("fecha", fecha_original)

        # Seleccionamos el registro y los futuros de la serie
        gastos_futuros = Gasto.query.filter(
            Gasto.usuario_id == usuario_id,
            Gasto.id_repeticion == gasto.id_repeticion,
            Gasto.fecha >= fecha_original
        ).order_by(Gasto.fecha).all()

        try:

            for gasto_futuro in gastos_futuros:

                diferencia_meses = (
                    (gasto_futuro.fecha.year - fecha_original.year) * 12
                    + gasto_futuro.fecha.month - fecha_original.month
                )

                # Actualizamos todos los campos excepto la fecha
                for campo, valor in datos.items():

                    if campo != "fecha":
                        setattr(gasto_futuro, campo, valor)

                # Desplazamos las fechas manteniendo la periodicidad
                gasto_futuro.fecha = (
                    fecha_nueva + relativedelta(months=diferencia_meses)
                )

            db.session.commit()

        except Exception:
            db.session.rollback()
            raise

        return gasto

    def eliminar(self, id_gasto, usuario_id):

        gasto = self.obtener_por_usuario(id_gasto, usuario_id)

        # Gasto individual
        if not gasto.id_repeticion:

            db.session.delete(gasto)
            db.session.commit()

            return

        # Guardamos la fecha seleccionada
        fecha_seleccionada = gasto.fecha

        # Seleccionamos el gasto y todos los futuros de la serie
        gastos_futuros = Gasto.query.filter(
            Gasto.usuario_id == usuario_id,
            Gasto.id_repeticion == gasto.id_repeticion,
            Gasto.fecha >= fecha_seleccionada
        ).all()

        try:

            for gasto_futuro in gastos_futuros:
                db.session.delete(gasto_futuro)

            db.session.commit()

        except Exception:
            db.session.rollback()
            raise