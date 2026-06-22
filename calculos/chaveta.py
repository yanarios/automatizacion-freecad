import math
from .comunes import obtener_tension_admisible

def calcular_chaveta(diametro_eje_mm: float, torque_nmm: float, sy_mpa: float) -> dict:

    if diametro_eje_mm <= 0 or torque_nmm <= 0 or sy_mpa <= 0:
        raise ValueError("Todos los valores deben ser mayores a cero.")

    # Tabla DIN 6885 — selección por diámetro de eje
    TABLA_DIN = [
        (6,   8,   2, 2), (8,  10,  3, 3), (10, 12,  4, 4),
        (12, 17,  5, 5), (17, 22,  6, 6), (22, 30,  8, 7),
        (30, 38, 10, 8), (38, 44, 12, 8), (44, 50, 14, 9),
        (50, 58, 16, 10),(58, 65, 18, 11),(65, 75, 20, 12),
        (75, 85, 22, 14),(85, 95, 25, 14),(95,110, 28, 16),
    ]

    b, h = None, None
    for d_min, d_max, ancho, alto in TABLA_DIN:
        if d_min <= diametro_eje_mm < d_max:
            b, h = ancho, alto
            break

    if b is None:
        raise ValueError(f"Diámetro {diametro_eje_mm}mm fuera del rango DIN 6885 (6–110mm).")

    tau_adm     = obtener_tension_admisible(sy_mpa / 2, 2.0)
    sigma_adm   = obtener_tension_admisible(sy_mpa, 2.0)
    radio       = diametro_eje_mm / 2
    fuerza_tang = torque_nmm / radio

    largo_corte      = fuerza_tang / (b * tau_adm)
    largo_aplastamiento = (2 * fuerza_tang) / (h * sigma_adm)
    largo_minimo     = max(largo_corte, largo_aplastamiento)
    largo_normalizado = math.ceil(largo_minimo / 5) * 5
    largo_normalizado = max(largo_normalizado, b * 4)

    return {
        "status": "success",
        "datos_analiticos": {
            "fuerza_tangencial_n": round(fuerza_tang, 2),
            "tau_adm_mpa":         round(tau_adm, 2),
            "sigma_adm_mpa":       round(sigma_adm, 2),
            "largo_por_corte_mm":  round(largo_corte, 2),
            "largo_por_aplast_mm": round(largo_aplastamiento, 2),
        },
        "geometria_mm": {
            "ancho_b":  b,
            "alto_h":   h,
            "largo_l":  largo_normalizado,
            "norma":    "DIN 6885"
        }
    }


if __name__ == "__main__":
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).parent.parent))

    resultado = calcular_chaveta(35.0, 32000.0, 310.0)
    print("Analítico:", resultado["datos_analiticos"])
    print("Geometría:", resultado["geometria_mm"])