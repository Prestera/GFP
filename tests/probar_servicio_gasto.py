from datetime import date
from app import app
from repositorios.repositorioGenericos import RepositorioGenerico
from servicios.servicio_gasto import ServicioGasto
from models.categoria import Categoria

with app.app_context():
#categoria 
    repositorio_categoria = RepositorioGenerico(Categoria)
    categoria = repositorio_categoria.crear({
        "nombre": "Alimentos"
    })    
    
    print("Categoría creada:")
    print("ID:", categoria.id_categoria)
    print("Nombre:", categoria.nombre)
    
# crear un gasto    
    servicio = ServicioGasto()
    
    gasto = servicio.crear({
        "monto": 1500,
        "fecha": date(2026, 9, 3),
        "descripcion": "Super",
        "usuario_id": 1,
        "categoria_id": categoria.id_categoria
    })
    
    print("\nGasto creado:")
    print("ID:", gasto.id_gasto)
    print("Monto:", gasto.monto)
    print("Fecha:", gasto.fecha)
    print("Descripción:", gasto.descripcion)
    print("Usuario:", gasto.usuario_id)
    print("Categoría:", gasto.categoria_id)
    
    gastos = servicio.listar_por_usuario(1)

    print("\nGastos del usuario 1:")

    for gasto in gastos:
        print(
            "ID:", gasto.id_gasto,
            "| Monto:", gasto.monto,
            "| Descripción:", gasto.descripcion
        )
        
    gasto_obtenido = servicio.obtener_por_usuario(1, 1)

    print("\nGasto obtenido:")
    print("ID:", gasto_obtenido.id_gasto)
    print("Monto:", gasto_obtenido.monto)
    print("Descripción:", gasto_obtenido.descripcion)
    
    gasto_actualizado = servicio.actualizar(1, 1,
        {
            "descripcion": "Supermercado actualizado"
        }
    )

    print("\nGasto actualizado:")
    print("ID:", gasto_actualizado.id_gasto)
    print("Descripción:", gasto_actualizado.descripcion)
    
    gastos = servicio.listar_por_usuario(1)

    print("\nGastos actuales:")

    for gasto in gastos:
        print(gasto.id_gasto, gasto.descripcion)
            
    servicio.eliminar(2, 1)

    print("\nGasto eliminado correctamente")     
    
    gastos = servicio.listar_por_usuario(1)

    print("\nGastos después de eliminar:")

    for gasto in gastos:
        print(gasto.id_gasto, gasto.descripcion)    