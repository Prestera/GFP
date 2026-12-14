from repositorios.repositorioGenericos import RepositorioGenerico
from models.categoria import Categoria
import unicodedata

class ServicioCategoria:

    def __init__(self):
        self.__repositorio = RepositorioGenerico(Categoria)

    def crear(self, datos):
        nombre = self.__normalizar_nombre(datos["nombre"])
        tipo = datos["tipo"]
        usuario_id = datos["usuario_id"]

        categorias = self.listar_por_usuario(usuario_id)

        for categoria in categorias:
            nombre_existente = self.__normalizar_nombre(categoria.nombre)

            if (nombre_existente == nombre and categoria.tipo == tipo):
                raise ValueError("Ya existe una categoría con ese nombre y tipo")

        datos["nombre"] = datos["nombre"].strip()

        return self.__repositorio.crear(datos)

    def listar_por_usuario(self, usuario_id):
        return self.__repositorio.listar_por({
            "usuario_id": usuario_id
        })

    def listar_activas_por_usuario(self, usuario_id, tipo):
        categorias = self.__repositorio.listar_por({
            "usuario_id": usuario_id,
            "tipo": tipo,
            "activa": True
        })

        return sorted(
            categorias,
            key=lambda categoria: categoria.nombre
        )

    def desactivar(self, id_categoria, usuario_id):
        self.__obtener_por_usuario(id_categoria, usuario_id)

        return self.__repositorio.actualizar(
            id_categoria,
            {"activa": False}
        )

    def reactivar(self, id_categoria, usuario_id):
        self.__obtener_por_usuario(id_categoria, usuario_id)

        return self.__repositorio.actualizar(
            id_categoria,
            {"activa": True}
        )
    def __normalizar_nombre(self, nombre):
        nombre = nombre.strip().casefold()

        nombre = unicodedata.normalize("NFD", nombre)

        nombre = "".join(
            caracter
            for caracter in nombre
            if unicodedata.category(caracter) != "Mn"
            )

        return nombre

    def __obtener_por_usuario(self, id_categoria, usuario_id):
        categorias = self.__repositorio.listar_por({
            "id_categoria": id_categoria,
            "usuario_id": usuario_id
        })

        if not categorias:
            raise ValueError(
                "Categoría no encontrada para este usuario"
            )
    
        return categorias[0]