# calculos/engranaje.py
import math
from .comunes import obtener_tension_admisible

def calcular_engranaje_recto(
    modulo: float,          
    dientes_pinon: int,     
    relacion_transmision: float,  
    potencia_kw: float,
    rpm_entrada: float,
    sy_mpa: float,
    diametro_agujero: float = 20.0 
) -> dict:
    """
    Calcula un par de engranajes rectos con perfil de evolvente.
    Criterio de resistencia a la flexión (Lewis) + factor dinámico (Barth).
    """
    if modulo <= 0 or dientes_pinon < 12:
        raise ValueError("Módulo debe ser > 0 y dientes mínimo 12 para evitar interferencia.")

    # 1. Geometría básica
    dientes_corona = round(dientes_pinon * relacion_transmision)
    dp_pinon  = modulo * dientes_pinon        # Diámetro primitivo piñón (mm)
    dp_corona = modulo * dientes_corona       # Diámetro primitivo corona (mm)
    da_pinon  = dp_pinon + 2 * modulo        # Diámetro exterior (addendum)
    da_corona = dp_corona + 2 * modulo
    df_pinon  = dp_pinon - 2.5 * modulo      # Diámetro interior (dedendum)
    df_corona = dp_corona - 2.5 * modulo
    distancia_centros = (dp_pinon + dp_corona) / 2
    if diametro_agujero >= df_pinon:
        raise ValueError(f"El agujero ({diametro_agujero}mm) es demasiado grande. Máximo permitido: {round(df_pinon - 5, 1)}mm")

    # 2. Cinemática
    rpm_salida = rpm_entrada / relacion_transmision
    omega = (2 * math.pi * rpm_entrada) / 60
    potencia_w = potencia_kw * 1000
    torque_pinon_nmm = (potencia_w / omega) * 1000
    velocidad_tangencial = (math.pi * dp_pinon * rpm_entrada) / 60000  # m/s

    # 3. Fuerza tangencial sobre el diente
    fuerza_tangencial = (2 * torque_pinon_nmm) / dp_pinon  # N

    # 4. Factor dinámico de Barth (velocidad en m/s)
    factor_barth = 3.05 / (3.05 + velocidad_tangencial)

   # 5. Factor de forma de Lewis (Y mayúscula)
    # La ecuación 0.154 - (0.912/Z) da el factor 'y' minúscula. 
    # Lo multiplicamos por pi para usarlo directamente con el Módulo normalizado.
    factor_y_minuscula = 0.154 - (0.912 / dientes_pinon)
    Y = math.pi * factor_y_minuscula

    # 6. Ancho de cara mínimo por resistencia a la flexión (Lewis)
    # El diente falla por flexión (viga), por lo que usamos el Sy completo, no el de corte (0.36).
    sigma_adm = obtener_tension_admisible(sy_mpa, 2.0)  # FS = 2.0
    
    # Ecuación de Lewis despejando el ancho
    ancho_cara = fuerza_tangencial / (factor_barth * modulo * Y * sigma_adm)
    
    # Reglas empíricas de diseño industrial:
    ancho_cara = math.ceil(ancho_cara / 5) * 5  # Normalizar a múltiplo de 5mm
    ancho_cara = max(ancho_cara, 8 * modulo)    # Un engranaje no debe ser más fino que 8*m
    ancho_cara = min(ancho_cara, 15 * modulo)   # Tope de seguridad para evitar dientes exageradamente largos

    # 7. Validación de interferencia
    angulo_presion_rad = math.radians(20)
    limite_interferencia = 2 / (math.sin(angulo_presion_rad) ** 2)
    if dientes_pinon < limite_interferencia:
        raise ValueError(f"Interferencia detectada. Mínimo {math.ceil(limite_interferencia)} dientes para m=20°.")

    return {
        "status": "success",
        "datos_analiticos": {
            "fuerza_tangencial_n":    round(fuerza_tangencial, 2),
            "velocidad_tangencial_ms": round(velocidad_tangencial, 3),
            "factor_barth":           round(factor_barth, 3),
            "factor_lewis_Y":         round(Y, 4),
            "torque_pinon_nmm":       round(torque_pinon_nmm, 2),
            "rpm_salida":             round(rpm_salida, 1),
        },
        "geometria_mm": {
            "modulo":              modulo,
            "dientes_pinon":       dientes_pinon,
            "dientes_corona":      dientes_corona,
            "diametro_prim_pinon": round(dp_pinon, 2),
            "diametro_prim_corona": round(dp_corona, 2),
            "diametro_ext_pinon":  round(da_pinon, 2),
            "diametro_ext_corona": round(da_corona, 2),
            "diametro_int_pinon":  round(df_pinon, 2),
            "diametro_int_corona": round(df_corona, 2),
            "distancia_centros":   round(distancia_centros, 2),
            "ancho_cara":          ancho_cara,
            "altura_diente":       round(2.25 * modulo, 2),
            "diametro_agujero":    diametro_agujero
        }
    }


if __name__ == "__main__":
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).parent.parent))

    resultado = calcular_engranaje_recto(
        modulo=3,
        dientes_pinon=20,
        relacion_transmision=3.0,
        potencia_kw=5.0,
        rpm_entrada=1450,
        sy_mpa=500
    )
    print("Analítico:", resultado["datos_analiticos"])
    print("Geometría:", resultado["geometria_mm"])