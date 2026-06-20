# calculos/resorte.py
import math
from .comunes import obtener_tension_admisible

def calcular_resorte(fuerza_max_n: float, deflexion_mm: float, sy_mpa: float) -> dict:
    """
    Calcula las dimensiones mecánicas y geométricas de un resorte helicoidal de compresión.
    Aplica el criterio de diseño por cortante estático con el Factor de Wahl.
    """
    if fuerza_max_n <= 0 or deflexion_mm <= 0:
        raise ValueError("La fuerza y la deflexión deben ser mayores a cero.")

    # 1. Tensión admisible al corte (Torsión en el alambre)
    # Para resortes de acero, el límite de fluencia al corte aproximado es Sys = 0.5 * Sy
    sys_mpa = sy_mpa * 0.50
    factor_seguridad = 1.5 # Un estándar seguro para resortes estáticos/baja fatiga
    tau_adm = obtener_tension_admisible(sys_mpa, factor_seguridad)

    # 2. Definir el Índice del Resorte (C = D/d)
    # El rango comercial e industrial óptimo según la literatura (Shigley) es entre 6 y 12.
    # Fijamos un valor intermedio ideal de C = 8 para iniciar el cálculo.
    C = 8.0

    # 3. Calcular el Factor de Wahl (Kw) para corregir la concentración de esfuerzos por curvatura
    Kw = ((4 * C - 1) / (4 * C - 4)) + (0.615 / C)

    # 4. Despejar el diámetro del alambre (d) a partir de la ecuación de esfuerzo de torsión:
    # tau = Kw * (8 * F * C) / (pi * d^2)  =>  d = sqrt( (Kw * 8 * F * C) / (pi * tau_adm) )
    numerador = Kw * 8 * fuerza_max_n * C
    denominador = math.pi * tau_adm
    diametro_alambre = math.sqrt(numerador / denominador)

    # Redondeamos al diámetro comercial superior (pasos comunes de 0.5mm)
    d = math.ceil(diametro_alambre * 2) / 2
    if d < 1.0: d = 1.0 # Mínimo 1mm de alambre por practicidad

    # 5. Recalcular la geometría real basada en el 'd' comercial fijado
    D_medio = C * d                    # Diámetro medio de la espira (mm)
    D_exterior = D_medio + d           # Diámetro exterior (útil para el espacio físico)
    
    # 6. Calcular el número de espiras activas (Na) usando el módulo de elasticidad transversal (G)
    # Para aceros comunes de resortes, G es aproximadamente 79300 MPa (79.3 GPa)
    G = 79300.0
    # Formula de deflexión: delta = (8 * F * D^3 * Na) / (d^4 * G)
    # Despejamos Na: Na = (delta * d^4 * G) / (8 * F * D^3)
    espiras_activas = (deflexion_mm * (d ** 4) * G) / (8 * fuerza_max_n * (D_medio ** 3))
    Na = round(espiras_activas, 1)
    if Na < 3: Na = 3.0 # Al menos 3 espiras activas por estabilidad

    # 7. Geometría final para extremos escuadrados y rectificados (Añade 2 espiras muertas de apoyo)
    espiras_totales = Na + 2.0
    
    # Altura de cierre sólido (cuando el resorte se comprime al máximo, espira contra espira)
    altura_solida = espiras_totales * d
    
    # Altura libre original (sin carga) considerando un 15% de holgura de seguridad para evitar choque
    altura_libre = altura_solida + deflexion_mm * 1.15
    
    # Paso entre espiras (p)
    paso = (altura_libre - d) / Na

    return {
        "status": "success",
        "datos_analiticos": {
            "factor_wahl": round(Kw, 3),
            "tau_adm_mpa": round(tau_adm, 2),
            "espiras_activas": Na
        },
        "geometria_mm": {
            "diametro_alambre": d,
            "diametro_medio": round(D_medio, 2),
            "diametro_exterior": round(D_exterior, 2),
            "espiras_totales": espiras_totales,
            "altura_libre": round(altura_libre, 2),
            "altura_solida": round(altura_solida, 2),
            "paso": round(paso, 2)
        }
    }

# Test rápido del módulo
if __name__ == "__main__":
    try:
        # Forzamos la ruta por si se ejecuta suelto
        import sys
        from pathlib import Path
        sys.path.append(str(Path(__file__).parent.parent))

        # Ejemplo: Resorte que soporte 500 N (~50 kg) y se comprima 30 mm (Acero Sy=800 MPa)
        resultado = calcular_resorte(fuerza_max_n=500.0, deflexion_mm=30.0, sy_mpa=800.0)
        print("¡Cálculo Exitoso de Resorte de Compresión!")
        print("Geometría para el CAD:", resultado["geometria_mm"])
    except Exception as e:
        print(f"Error en el test: {e}")