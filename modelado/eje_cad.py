# modelado/eje_cad.py
import sys
from pathlib import Path

# Aseguramos importaciones del mismo directorio
sys.path.append(str(Path(__file__).parent))
import comunes_cad
import FreeCAD as App
import Part

def generar_eje_3d(geometria: dict, nombre_archivo: str = "eje_disenado.step") -> str:
    """
    Toma las dimensiones calculadas y modela un eje escalonado en 3D.
    Retorna la ruta del archivo .STEP generado dentro de /salidas.
    """
    # 1. Crear documento limpio
    doc = comunes_cad.crear_documento_limpio("EjeAutomatizado")
    
    dc = geometria["diametro_centro"]
    de = geometria["diametro_extremos"]
    lc = geometria["largo_centro"]
    le = geometria["largo_asiento_extremos"]
    
    # 2. Modelar las secciones cilíndricas (Radio, Altura, PuntoBase, VectorDireccion)
    # Extremo Izquierdo
    cilindro_izq = Part.makeCylinder(de / 2, le, App.Vector(0, 0, 0), App.Vector(1, 0, 0))
    # Cuerpo Central
    cilindro_centro = Part.makeCylinder(dc / 2, lc, App.Vector(le, 0, 0), App.Vector(1, 0, 0))
    # Extremo Derecho
    cilindro_der = Part.makeCylinder(de / 2, le, App.Vector(le + lc, 0, 0), App.Vector(1, 0, 0))
    
    # 3. Fusión booleana para unir las 3 piezas en un solo cuerpo
    fusion_1 = cilindro_centro.fuse(cilindro_izq)
    eje_completo = fusion_1.fuse(cilindro_der)
    
    # 4. Registrar en el árbol de FreeCAD y recalcular
    objeto_cad = doc.addObject("Part::Feature", "Eje_Escalonado")
    objeto_cad.Shape = eje_completo
    doc.recompute()
    
    # 5. Exportar usando tu lógica ordenada a /salidas
    ruta_step = comunes_cad.exportar_a_step(doc, nombre_archivo)
    ruta_stl  = comunes_cad.exportar_a_stl(doc, nombre_archivo.replace(".step", ".stl"))
    return {"step": ruta_step, "stl": ruta_stl}

# Test local
if __name__ == "__main__":
    geometria_prueba = {
        'diametro_centro': 15, 'diametro_extremos': 10, 
        'largo_centro': 276.0, 'largo_asiento_extremos': 12, 'largo_total': 300.0
    }
    try:
        print("Iniciando modelado 3D del Eje...")
        ruta = generar_eje_3d(geometria_prueba)
        print(f"¡Modelado de eje exitoso! Guardado en: {ruta}")
    except Exception as e:
        print(f"Error en el modelado del eje: {e}")