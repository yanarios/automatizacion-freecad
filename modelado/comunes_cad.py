# modelado/comunes_cad.py
import sys
import os


# --- VÍNCULO CON FREECAD 1.1 ---
ruta_freecad = r"C:\Program Files\FreeCAD 1.1\bin"

if not os.path.exists(ruta_freecad):
    ruta_freecad = r"C:\Program Files\FreeCAD 1.1.1\bin"

if ruta_freecad not in sys.path and os.path.exists(ruta_freecad):
    sys.path.append(ruta_freecad)

try:
    import FreeCAD as App
    import Part
    print("¡Conexión exitosa con la API de FreeCAD 1.1!")
except ImportError:
    raise ImportError(
        f"No se pudo encontrar la librería de FreeCAD en '{ruta_freecad}'. "
        "Por favor, verificá cómo se llama la carpeta en C:\\Program Files."
    )

def crear_documento_limpio(nombre_proyecto: str):
    try:
        App.closeDocument(nombre_proyecto)
    except:
        pass
    doc = App.newDocument(nombre_proyecto)
    return doc

def exportar_a_step(doc, nombre_archivo_salida: str) -> str:
    """
    Busca los objetos geométricos y los exporta a formato .STEP dentro de la carpeta /salidas.
    """
    objetos = doc.findObjects(Type="Part::Feature")
    if not objetos:
        raise ValueError("No se encontraron objetos geométricos válidos para exportar.")
    
    # Buscamos la raíz del proyecto (subiendo dos niveles desde modelado/)
    ruta_raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    
    # Creamos la carpeta 'salidas' de forma segura gracias a tu lógica
    carpeta_salidas = os.path.join(ruta_raiz, "salidas")
    os.makedirs(carpeta_salidas, exist_ok=True)
    
    # Armamos la ruta final apuntando adentro de esa carpeta
    ruta_salida = os.path.join(carpeta_salidas, nombre_archivo_salida)
    
    # Exportamos usando la API de Part
    Part.export(objetos, ruta_salida)
    return ruta_salida

def exportar_a_stl(doc, nombre_archivo: str) -> str:
    import Mesh
    import Part
    
    ruta_raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    carpeta = os.path.join(ruta_raiz, "salidas")
    os.makedirs(carpeta, exist_ok=True)
    ruta = os.path.join(carpeta, nombre_archivo)

    objetos = doc.findObjects(Type="Part::Feature")
    if not objetos:
        raise ValueError("No hay objetos para exportar.")

    # Convertir cada forma Part a Mesh explícitamente
    meshes = []
    for obj in objetos:
        mesh = Mesh.Mesh()
        mesh.addMesh(Mesh.Mesh(obj.Shape.tessellate(0.1)))
        meshes.append(mesh)

    mesh_final = meshes[0]
    for m in meshes[1:]:
        mesh_final.addMesh(m)

    mesh_final.write(ruta)
    return ruta