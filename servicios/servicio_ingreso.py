from repositorios.repositorioGenericos import RepositorioGenerico
from models.ingreso import Ingreso
from dateutil.relativedelta import relativedelta
from models import db
from uuid import uuid4


class ServicioIngreso:

    def __init__(self):
        self.__repositorio = RepositorioGenerico(Ingreso)

    def crear(self, datos):

        datos = datos.copy()
        cantidad_meses = datos.pop("cantidad_meses", 1)
        fecha_inicial = datos["fecha"]

        registros = []

        id_repeticion = str(uuid4()) if cantidad_meses > 1 else None

        try:

            for numero_mes in range(cantidad_meses):

                datos_ingreso = datos.copy()

                datos_ingreso["fecha"] = (
                    fecha_inicial + relativedelta(months=numero_mes)
                )

                datos_ingreso["id_repeticion"] = id_repeticion

                ingreso = self.__repositorio.crear(
                    datos_ingreso,
                    confirmar=False
                )

                registros.append(ingreso)

            db.session.commit()

        except Exception:
            db.session.rollback()
            raise

        return registros

    def listar_por_usuario(self, usuario_id):

        return self.__repositorio.listar_por({
            "usuario_id": usuario_id
        })

    def obtener_por_usuario(self, id_ingreso, usuario_id):

        ingresos = self.__repositorio.listar_por({
            "id_ingreso": id_ingreso,
            "usuario_id": usuario_id
        })

        if not ingresos:
            raise ValueError("No existe el ingreso para este usuario.")

        return ingresos[0]

    def actualizar(self, id_ingreso, usuario_id, datos):

        ingreso = self.obtener_por_usuario(id_ingreso, usuario_id)

        # Ingreso individual
        if not ingreso.id_repeticion:

            for campo, valor in datos.items():
                setattr(ingreso, campo, valor)

            db.session.commit()

            return ingreso

        # Guardamos la fecha original
        fecha_original = ingreso.fecha
        fecha_nueva = datos.get("fecha", fecha_original)

        # Seleccionamos el ingreso y los futuros de la serie
        ingresos_futuros = Ingreso.query.filter(
            Ingreso.usuario_id == usuario_id,
            Ingreso.id_repeticion == ingreso.id_repeticion,
            Ingreso.fecha >= fecha_original
        ).order_by(Ingreso.fecha).all()

        try:

            for ingreso_futuro in ingresos_futuros:

                diferencia_meses = (
                    (ingreso_futuro.fecha.year - fecha_original.year) * 12
                    + ingreso_futuro.fecha.month - fecha_original.month
                )

                # Actualizamos todos los campos excepto la fecha
                for campo, valor in datos.items():

                    if campo != "fecha":
                        setattr(ingreso_futuro, campo, valor)

                # Desplazamos las fechas manteniendo la periodicidad
                ingreso_futuro.fecha = (
                    fecha_nueva + relativedelta(months=diferencia_meses)
                )

            db.session.commit()

        except Exception:
            db.session.rollback()
            raise

        return ingreso

    def eliminar(self, id_ingreso, usuario_id):

        ingreso = self.obtener_por_usuario(id_ingreso, usuario_id)

        # Ingreso individual
        if not ingreso.id_repeticion:

            db.session.delete(ingreso)
            db.session.commit()

            return

        # Guardamos la fecha seleccionada
        fecha_seleccionada = ingreso.fecha

        # Seleccionamos el ingreso y todos los futuros de la serie
        ingresos_futuros = Ingreso.query.filter(
            Ingreso.usuario_id == usuario_id,
            Ingreso.id_repeticion == ingreso.id_repeticion,
            Ingreso.fecha >= fecha_seleccionada
        ).all()

        try:

            for ingreso_futuro in ingresos_futuros:
                db.session.delete(ingreso_futuro)

            db.session.commit()

        except Exception:
            db.session.rollback()
            raise