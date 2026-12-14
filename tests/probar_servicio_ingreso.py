from datetime import date

from app import app
from servicios.servicio_ingreso import ServicioIngreso
from repositorios.repositorioGenericos import RepositorioGenerico
from models.categoria import Categoria


with app.app_context():

    repositorio_categoria = RepositorioGenerico(Categoria)

    categoria = repositorio_categoria.crear({
        "nombre": "Trabajo"
    })

    servicio = ServicioIngreso()

    ingreso = servicio.crear({
        "monto": 500000,
        "fecha": date(2026, 9, 3),
        "descripcion": "Sueldo",
        "usuario_id": 1,
        "categoria_id": categoria.id_categoria
    })

    print("Ingreso creado:")
    print("ID:", ingreso.id_ingreso)
    print("Monto:", ingreso.monto)
    print("Fecha:", ingreso.fecha)
    print("Descripción:", ingreso.descripcion)
    print("Usuario:", ingreso.usuario_id)
    print("Categoría:", ingreso.categoria_id)
    
    ingresos = servicio.listar_por_usuario(1)

    print("\nIngresos del usuario 1:")

    for ingreso in ingresos:
        print(
            "ID:", ingreso.id_ingreso,
            "| Monto:", ingreso.monto,
            "| Descripción:", ingreso.descripcion
        )
        
    ingreso_obtenido = servicio.obtener_por_usuario(1, 1)

    print("\nIngreso obtenido:")
    print("ID:", ingreso_obtenido.id_ingreso)
    print("Monto:", ingreso_obtenido.monto)
    print("Descripción:", ingreso_obtenido.descripcion)
    
    ingreso_actualizado = servicio.actualizar(1, 1,
        {
            "descripcion": "Sueldo actualizado"
        }
    )

    print("\nIngreso actualizado:")
    print("ID:", ingreso_actualizado.id_ingreso)
    print("Descripción:", ingreso_actualizado.descripcion)            
    
    servicio.eliminar(2, 1)

    print("\nIngreso eliminado correctamente")  
    
    ingresos = servicio.listar_por_usuario(1)

    print("\nIngresos después de eliminar:")

    for ingreso in ingresos:
        print(
            "ID:", ingreso.id_ingreso,
            "| Monto:", ingreso.monto,
            "| Descripción:", ingreso.descripcion
        )
        
    ingreso_actualizado = servicio.actualizar(
    1,
    1,
    {
        "descripcion": "Sueldo actualizado"
    }
    )

    print("\nIngreso actualizado:")
    print("ID:", ingreso_actualizado.id_ingreso)
    print("Descripción:", ingreso_actualizado.descripcion)              