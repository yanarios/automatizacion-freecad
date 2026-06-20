# calculos/eje.py
import math
from .comunes import calcular_torque, obtener_tension_admisible

def calcular_eje(potencia_kw: float, rpm: float, sy_mpa: float, distancia_mm: float) -> dict:
    """
    Calcula las dimensiones completas de un eje escalonado por resistencia a la torsión.
    
    Parámetros:
        potencia_kw  : Potencia transmitida (kW)
        rpm          : Velocidad angular (RPM)
        sy_mpa       : Resistencia a la fluencia del material (MPa)
        distancia_mm : Largo total o distancia entre apoyos (mm)
    
    Retorna dict con todas las medidas detalladas listas para modelar en FreeCAD.
    """
    # 1. Traer cálculos del módulo común (pasamos el torque de N-m a N-mm)
    torque_nm = calcular_torque(potencia_kw, rpm)
    torque_nmm = torque_nm * 1000

    # 2. Esfuerzo cortante admisible (Tresca + FS=2)
    sy_corte = sy_mpa / 2
    factor_seguridad = 2.0
    tau_adm = obtener_tension_admisible(sy_corte, factor_seguridad) # MPa

    # 3. Diámetro mínimo por torsión pura en el centro
    diametro_mm = ((16 * torque_nmm) / (math.pi * tau_adm)) ** (1/3)

    # 4. Normalizar al múltiplo de 5 superior (muy buen criterio comercial)
    diametro_centro = math.ceil(diametro_mm / 5) * 5

    # 5. Geometría del escalonado para los extremos (asientos de rodamientos)
    # Las puntas suelen ser un escalón más chicas (múltiplo de 5 inferior o 85%)
    diametro_extremos = math.ceil((diametro_centro * 0.85) / 5) * 5
    
    # Si al reducirlo nos da igual (por culpa del redondeo), le restamos 5mm fijos
    if diametro_extremos == diametro_centro:
        diametro_extremos -= 5

    # El largo del asiento del rodamiento suele ser proporcional a su diámetro
    largo_asiento = math.ceil(diametro_extremos * 1.2)
    largo_centro = distancia_mm - (2 * largo_asiento)

    # Validación geométrica mínima
    if largo_centro <= 20:
        raise ValueError("La distancia total es muy corta para alojar los escalones del eje.")

    return {
        "status": "success",
        "datos_analiticos": {
            "torque_nmm": round(torque_nmm, 2),
            "tau_adm_mpa": round(tau_adm, 2),
        },
        "geometria_mm": {
            "diametro_centro": diametro_centro,
            "diametro_extremos": diametro_extremos,
            "largo_centro": largo_centro,
            "largo_asiento_extremos": largo_asiento,
            "largo_total": distancia_mm
        }
    }

# Test rápido integrado (¡mantenemos tu idea!)
if __name__ == "__main__":
    # Para probar este archivo suelto sin romper las importaciones relativas,
    # recordar que dentro del entorno se ejecuta como módulo: python -m calculos.eje
    try:
        # Simulamos las funciones comunes acá abajo solo para el test rápido local si se ejecuta directo
        import sys
        from pathlib import Path
        sys.path.append(str(Path(__file__).parent.parent))
        
        resultado = calcular_eje(
            potencia_kw=5.0,
            rpm=1450.0,
            sy_mpa=250.0,
            distancia_mm=300.0
        )
        print("¡Cálculo Exitoso de Eje Escalonado!")
        print("Datos Analíticos:", resultado["datos_analiticos"])
        print("Geometría para FreeCAD:", resultado["geometria_mm"])
    except Exception as e:
        print(f"Resultado del test: {e}")