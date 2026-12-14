from app import app
from models import db
from models.usuario import Usuario
from repositorios.repositorioGenericos import RepositorioGenerico


with app.app_context():

    repositorio = RepositorioGenerico(Usuario)

#    usuario = repositorio.crear({
#        "nombre": "Pedro",
#        "username": "Pedro123",
#        "password": "1234"
#    })

#    print("Usuario creado:")
#    print("ID:", usuario.id_usuario)
#    print("Nombre:", usuario.nombre)
#    print("Username:", usuario.username)
    
    usuarios = repositorio.listar()

    print("Usuarios registrados:")

    for usuario in usuarios:
        print(
            usuario.id_usuario,
            usuario.nombre,
            usuario.username
        )
        
    usuario = repositorio.obtener(2)
    
    print("\nUsuario obtenido: ")
    
    if usuario:
        print("ID:", usuario.id_usuario)
        print("Nombre:", usuario.nombre)
        print("Username:", usuario.username)
    else:
        print("Usuario no encontrado")        
        
    usuario = repositorio.actualizar(
        1,
        {
            "nombre": "Juan Pérez"
        }
    )

    print("\nUsuario actualizado:")
    print("ID:", usuario.id_usuario)
    print("Nombre:", usuario.nombre)
    print("Username:", usuario.username)    
    
    usuario = repositorio.obtener(1)

    print("\nComprobación:")
    print("Nombre:", usuario.nombre)
    
    repositorio.eliminar(1)

    print("\nUsuario eliminado correctamente")
    
    usuarios = repositorio.listar()

    print("\nUsuarios después de eliminar:")

    for usuario in usuarios:
        print(
            usuario.id_usuario,
            usuario.nombre,
            usuario.username
        )
    