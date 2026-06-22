from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class Material(db.Model):
    __tablename__ = "materiales"
    id            = db.Column(db.Integer, primary_key=True)
    nombre        = db.Column(db.String(100), nullable=False)
    categoria     = db.Column(db.String(50), nullable=False)
    sy_mpa        = db.Column(db.Float, nullable=False)
    su_mpa        = db.Column(db.Float, nullable=True)
    elasticidad_gpa = db.Column(db.Float, nullable=True)
    densidad_kg_m3  = db.Column(db.Float, nullable=True)

    def to_dict(self):
        return {
            "id":       self.id,
            "nombre":   self.nombre,
            "categoria": self.categoria,
            "sy_mpa":   self.sy_mpa,
            "su_mpa":   self.su_mpa,
        }

class HistorialCalculo(db.Model):
    __tablename__ = "historial"
    id            = db.Column(db.Integer, primary_key=True)
    componente    = db.Column(db.String(50), nullable=False)
    fecha         = db.Column(db.DateTime, default=datetime.utcnow)
    material_id   = db.Column(db.Integer, db.ForeignKey("materiales.id"), nullable=True)
    material      = db.relationship("Material", backref="calculos")
    parametros    = db.Column(db.JSON, nullable=False)
    resultados    = db.Column(db.JSON, nullable=False)

    def to_dict(self):
        return {
            "id":          self.id,
            "componente":  self.componente,
            "fecha":       self.fecha.strftime("%Y-%m-%d %H:%M"),
            "material":    self.material.nombre if self.material else None,
            "parametros":  self.parametros,
            "resultados":  self.resultados,
        }