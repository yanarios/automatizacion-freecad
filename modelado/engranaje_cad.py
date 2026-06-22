# modelado/engranaje_cad.py
import sys
import math
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent))
from modelado import comunes_cad
import FreeCAD as App
import Part

def generar_perfil_engranaje_completo(modulo, z):
    """
    Genera el contorno completo del engranaje como una sola lista continua de puntos.
    Evita los errores de "Open Wire" y las fusiones booleanas fallidas.
    """
    angulo_presion = math.radians(20)
    dp = modulo * z
    da = dp + 2 * modulo
    df = dp - 2.5 * modulo
    rb = (dp / 2) * math.cos(angulo_presion)
    paso_angular = 2 * math.pi / z

    # Cálculo exacto del espesor del diente según norma ISO
    inv_alpha = math.tan(angulo_presion) - angulo_presion
    theta_mirror = (math.pi / z) + 2 * inv_alpha

    t_max = math.sqrt((da / 2)**2 / rb**2 - 1)
    
    # Prevención para engranajes grandes donde la raíz supera el círculo base
    t_min = 0.0
    if df / 2 > rb:
        t_min = math.sqrt((df / 2)**2 / rb**2 - 1)
        
    puntos_totales = []
    
    for i in range(z):
        offset = i * paso_angular
        
        # 1. Flanco Derecho (Evolvente)
        puntos_der = []
        pasos_evolvente = 15
        for step in range(pasos_evolvente + 1):
            t = t_min + (t_max - t_min) * step / pasos_evolvente
            x = rb * (math.cos(t) + t * math.sin(t))
            y = rb * (math.sin(t) - t * math.cos(t))
            puntos_der.append(App.Vector(x, y, 0))
            
        # 2. Flanco Izquierdo (Espejo del derecho)
        puntos_izq = []
        for p in puntos_der:
            ang = math.atan2(p.y, p.x)
            r = math.sqrt(p.x**2 + p.y**2)
            ang_nuevo = theta_mirror - ang
            puntos_izq.append(App.Vector(r * math.cos(ang_nuevo), r * math.sin(ang_nuevo), 0))
        puntos_izq.reverse() # Invertir para que la línea baje desde la punta a la raíz

        diente_puntos = []
        
        # 3. Conexión vertical si existe un hueco entre la raíz y la evolvente
        if df / 2 < rb:
            diente_puntos.append(App.Vector(df / 2, 0, 0))
            
        diente_puntos.extend(puntos_der)
        
        # 4. Arco de cabeza (Top arc)
        ang_cabeza_der = math.atan2(puntos_der[-1].y, puntos_der[-1].x)
        ang_cabeza_izq = math.atan2(puntos_izq[0].y, puntos_izq[0].x)
        pasos_arco = 5
        for j in range(1, pasos_arco):
            ang = ang_cabeza_der + (ang_cabeza_izq - ang_cabeza_der) * j / pasos_arco
            diente_puntos.append(App.Vector((da/2) * math.cos(ang), (da/2) * math.sin(ang), 0))
            
        diente_puntos.extend(puntos_izq)
        
        # 5. Conexión vertical bajando hasta la raíz
        if df / 2 < rb:
            ang_raiz_izq = math.atan2(puntos_izq[-1].y, puntos_izq[-1].x)
            diente_puntos.append(App.Vector((df/2) * math.cos(ang_raiz_izq), (df/2) * math.sin(ang_raiz_izq), 0))
            
        # 6. Arco de pie (Bottom arc) que conecta con el siguiente diente
        ang_pie_inicio = math.atan2(diente_puntos[-1].y, diente_puntos[-1].x)
        ang_pie_fin = paso_angular
        for j in range(1, pasos_arco):
            ang = ang_pie_inicio + (ang_pie_fin - ang_pie_inicio) * j / pasos_arco
            diente_puntos.append(App.Vector((df/2) * math.cos(ang), (df/2) * math.sin(ang), 0))

        # 7. Posicionar el diente completo en la rueda dentada
        for p in diente_puntos:
            ang_rot = math.atan2(p.y, p.x) + offset
            r = math.sqrt(p.x**2 + p.y**2)
            puntos_totales.append(App.Vector(r * math.cos(ang_rot), r * math.sin(ang_rot), 0))

    # Cerrar el contorno uniendo el último punto con el primero
    puntos_totales.append(puntos_totales[0])
    
    return puntos_totales

def generar_engranaje_3d(geometria: dict, nombre_archivo: str = "engranaje_disenado.step") -> dict:
    doc = comunes_cad.crear_documento_limpio("EngranajeAutomatizado")

    modulo = geometria["modulo"]
    z = geometria["dientes_pinon"]
    ancho = geometria["ancho_cara"]

    # Generamos la curva 2D cerrada
    puntos_perfil = generar_perfil_engranaje_completo(modulo, z)
    
    # Magia de FreeCAD: Creamos el polígono y lo transformamos en cara sólida
    wire = Part.makePolygon(puntos_perfil)
    cara = Part.Face(wire)
    
    # Extruimos todo el engranaje de un solo golpe
    # Extruimos todo el engranaje
    cuerpo_engranaje = cara.extrude(App.Vector(0, 0, ancho))

    # --- AGREGADO: CREACIÓN DEL HUECO ---
    diametro_hueco = geometria.get("diametro_agujero", 20.0)
    radio_hueco = diametro_hueco / 2.0

    cilindro_agujero = Part.makeCylinder(radio_hueco, ancho)
    engranaje_final = cuerpo_engranaje.cut(cilindro_agujero)

    # Registramos el sólido ya cortado
    obj = doc.addObject("Part::Feature", "Engranaje")
    obj.Shape = engranaje_final
    doc.recompute()

    ruta_step = comunes_cad.exportar_a_step(doc, nombre_archivo)
    ruta_stl  = comunes_cad.exportar_a_stl(doc, nombre_archivo.replace(".step", ".stl"))
    
    return {"step": ruta_step, "stl": ruta_stl}

if __name__ == "__main__":
    geometria_prueba = {
        "modulo": 4.0, "dientes_pinon": 20, "ancho_cara": 50.0
    }
    try:
        print("Modelando engranaje...")
        rutas = generar_engranaje_3d(geometria_prueba)
        print(f"Exitoso: {rutas}")
    except Exception as e:
        print(f"Error: {e}")