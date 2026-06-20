# modelado/resorte_cad.py
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent))
import comunes_cad
import FreeCAD as App
import Part

def generar_resorte_3d(geometria: dict, nombre_archivo: str = "resorte_disenado.step") -> str:
    doc = comunes_cad.crear_documento_limpio("ResorteAutomatizado")
    
    d_alambre = geometria["diametro_alambre"]
    d_medio   = geometria["diametro_medio"]
    altura    = geometria["altura_libre"]
    paso      = geometria["paso"]
    
    # 1. Trayectoria helicoidal
    helice = Part.makeHelix(paso, altura, d_medio / 2)
    wire_helice = Part.Wire([helice])
    
    # 2. Círculo de sección en el punto inicial de la hélice
    punto_inicio = wire_helice.Vertexes[0].Point
    circulo = Part.makeCircle(d_alambre / 2, punto_inicio, App.Vector(0, 1, 0))
    wire_perfil = Part.Wire([circulo])
    
    # 3. makePipe — barre el perfil a lo largo de la trayectoria
    resorte_solido = wire_helice.makePipe(wire_perfil)
    
    # 4. Registrar y exportar
    obj = doc.addObject("Part::Feature", "Resorte")
    obj.Shape = resorte_solido
    doc.recompute()
    
    ruta_step = comunes_cad.exportar_a_step(doc, nombre_archivo)
    ruta_stl  = comunes_cad.exportar_a_stl(doc, nombre_archivo.replace(".step", ".stl"))
    return {"step": ruta_step, "stl": ruta_stl}

    
if __name__ == "__main__":
    geometria_prueba = {
        'diametro_alambre': 7.0, 'diametro_medio': 56.0, 
        'altura_libre': 105.2, 'paso': 12.12
    }
    try:
        print("Iniciando modelado 3D del Resorte con la API de FreeCAD 1.1...")
        ruta = generar_resorte_3d(geometria_prueba)
        print(f"¡Modelado de resorte exitoso! Guardado en: {ruta}")
    except Exception as e:
        print(f"Error en el modelado del resorte: {e}")