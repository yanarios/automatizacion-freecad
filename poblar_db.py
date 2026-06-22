from server import app
from database import db, Material

MATERIALES = [
    # Ejes
    {"nombre": "Acero 1020 (HR)",      "categoria": "eje",     "sy_mpa": 210, "su_mpa": 380, "elasticidad_gpa": 200, "densidad_kg_m3": 7850},
    {"nombre": "Acero 1045 (HR)",      "categoria": "eje",     "sy_mpa": 310, "su_mpa": 570, "elasticidad_gpa": 200, "densidad_kg_m3": 7850},
    {"nombre": "Acero 1045 (T/T)",     "categoria": "eje",     "sy_mpa": 530, "su_mpa": 625, "elasticidad_gpa": 200, "densidad_kg_m3": 7850},
    {"nombre": "Acero 4140 (T/T)",     "categoria": "eje",     "sy_mpa": 655, "su_mpa": 760, "elasticidad_gpa": 200, "densidad_kg_m3": 7850},
    {"nombre": "Acero 4340 (T/T)",     "categoria": "eje",     "sy_mpa": 470, "su_mpa": 745, "elasticidad_gpa": 200, "densidad_kg_m3": 7850},
    {"nombre": "Acero inoxidable 304", "categoria": "eje",     "sy_mpa": 215, "su_mpa": 505, "elasticidad_gpa": 193, "densidad_kg_m3": 8000},
    # Resortes
    {"nombre": "Acero ASTM A228",      "categoria": "resorte", "sy_mpa": 800, "su_mpa": 1000, "elasticidad_gpa": 207, "densidad_kg_m3": 7850},
    {"nombre": "Acero inoxidable 302", "categoria": "resorte", "sy_mpa": 700, "su_mpa": 860,  "elasticidad_gpa": 193, "densidad_kg_m3": 8000},
    {"nombre": "Acero cromo-vanadio A232", "categoria": "resorte", "sy_mpa": 900, "su_mpa": 1100, "elasticidad_gpa": 207, "densidad_kg_m3": 7850},
    {"nombre": "Acero cromo-silicio A401", "categoria": "resorte", "sy_mpa": 1000, "su_mpa": 1300, "elasticidad_gpa": 207, "densidad_kg_m3": 7850},
    {"nombre": "Acero 1065 templado",  "categoria": "resorte", "sy_mpa": 620, "su_mpa": 800,  "elasticidad_gpa": 200, "densidad_kg_m3": 7850},

    {"nombre": "Acero 1045 (HR)",  "categoria": "chaveta", "sy_mpa": 310, "su_mpa": 570, "elasticidad_gpa": 200, "densidad_kg_m3": 7850},
    {"nombre": "Acero 1045 (T/T)", "categoria": "chaveta", "sy_mpa": 530, "su_mpa": 625, "elasticidad_gpa": 200, "densidad_kg_m3": 7850},
    {"nombre": "Acero 4140 (T/T)", "categoria": "chaveta", "sy_mpa": 655, "su_mpa": 760, "elasticidad_gpa": 200, "densidad_kg_m3": 7850},

    {"nombre": "Acero 1045 (T/T)",     "categoria": "engranaje", "sy_mpa": 530, "su_mpa": 625, "elasticidad_gpa": 200, "densidad_kg_m3": 7850},
    {"nombre": "Acero 4140 (T/T)",     "categoria": "engranaje", "sy_mpa": 655, "su_mpa": 760, "elasticidad_gpa": 200, "densidad_kg_m3": 7850},
    {"nombre": "Acero 4340 (T/T)",     "categoria": "engranaje", "sy_mpa": 470, "su_mpa": 745, "elasticidad_gpa": 200, "densidad_kg_m3": 7850},
    {"nombre": "Fundición gris G1800", "categoria": "engranaje", "sy_mpa": 120, "su_mpa": 180, "elasticidad_gpa": 100, "densidad_kg_m3": 7200},

]

with app.app_context():
    db.create_all()
    for m in MATERIALES:
        existe = Material.query.filter_by(nombre=m["nombre"], categoria=m["categoria"]).first()
        if not existe:
            db.session.add(Material(**m))
    db.session.commit()
    print(f"✓ Base de datos actualizada.")