from models import db 

class Categoria(db.Model):
    __tablename__ = "categorias"
    
    id_categoria = db.Column(db.Integer, primary_key=True, autoincrement=True)
    nombre = db.Column(db.String(50), nullable=False)
    tipo = db.Column(db.String(20),nullable=False)
    usuario_id = db.Column(db.Integer,  db.ForeignKey("usuarios.id_usuario"), nullable=False)
    activa = db.Column(db.Boolean, nullable=False, default=True)
    usuario = db.relationship("Usuario", backref="categorias")