import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))
from modelado import comunes_cad
import FreeCAD as App
import Part

def generar_chaveta_3d(geometria: dict, nombre_archivo: str = "chaveta_disenada.step") -> dict:
    doc = comunes_cad.crear_documento_limpio("Chaveta")

    b = geometria["ancho_b"]
    h = geometria["alto_h"]
    l = geometria["largo_l"]

    # Chaveta prismática — cuerpo rectangular simple
    cuerpo = Part.makeBox(l, b, h)

    # Redondeo de extremos (radio = b/2) para chaveta tipo A DIN 6885
    radio = b / 2
    cilindro_izq = Part.makeCylinder(radio, h, App.Vector(0, radio, 0), App.Vector(0, 0, 1))
    cilindro_der = Part.makeCylinder(radio, h, App.Vector(l, radio, 0), App.Vector(0, 0, 1))

    chaveta = cuerpo.fuse(cilindro_izq).fuse(cilindro_der)

    obj = doc.addObject("Part::Feature", "Chaveta")
    obj.Shape = chaveta
    doc.recompute()

    ruta_step = comunes_cad.exportar_a_step(doc, nombre_archivo)
    ruta_stl  = comunes_cad.exportar_a_stl(doc, nombre_archivo.replace(".step", ".stl"))
    return {"step": ruta_step, "stl": ruta_stl}


if __name__ == "__main__":
    geometria_prueba = {"ancho_b": 8, "alto_h": 7, "largo_l": 40}
    try:
        print("Modelando chaveta...")
        rutas = generar_chaveta_3d(geometria_prueba)
        print(f"Exitoso: {rutas}")
    except Exception as e:
        print(f"Error: {e}")