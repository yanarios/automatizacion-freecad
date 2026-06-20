# calculos/rodamiento.py
import math
from .comunes import obtener_tension_admisible

def calcular_rodamiento(
    fuerza_radial_n: float,
    fuerza_axial_n: float,
    rpm: float,
    vida_requerida_horas: float,
    confiabilidad_pct: float,
    tipo: str = "bolas"
) -> dict:

    if confiabilidad_pct not in [90, 95, 96, 97, 98, 99]:
        raise ValueError("Confiabilidad debe ser: 90, 95, 96, 97, 98 o 99 %.")
    if rpm <= 0:
        raise ValueError("RPM debe ser mayor a cero.")

    FACTOR_CONFIABILIDAD = {90: 1.00, 95: 0.62, 96: 0.53, 97: 0.44, 98: 0.33, 99: 0.21}
    a1 = FACTOR_CONFIABILIDAD[confiabilidad_pct]

    p = 3.0 if tipo == "bolas" else 10/3

    vida_revoluciones = vida_requerida_horas * rpm * 60

    X, Y = _factores_carga_combinada(fuerza_radial_n, fuerza_axial_n, tipo)
    carga_equivalente = X * fuerza_radial_n + Y * fuerza_axial_n

    capacidad_dinamica = carga_equivalente * ((vida_revoluciones / (a1 * 1e6)) ** (1 / p))

    vida_nominal_L10 = (capacidad_dinamica / carga_equivalente) ** p
    vida_horas_L10   = vida_nominal_L10 / (rpm * 60)
    vida_ajustada    = a1 * vida_nominal_L10
    vida_horas_ajustada = vida_ajustada / (rpm * 60)

    velocidad_referencia = _velocidad_referencia(capacidad_dinamica, tipo)
    factor_velocidad     = _factor_velocidad(rpm, velocidad_referencia)

    carga_estatica_minima = 0.5 * carga_equivalente

    numero_serie = _seleccionar_serie(capacidad_dinamica, tipo)

    if vida_horas_ajustada < vida_requerida_horas:
        raise ValueError(
            f"Rodamiento insuficiente. Vida ajustada {round(vida_horas_ajustada)} h "
            f"< requerida {vida_requerida_horas} h. Aumentá la capacidad dinámica."
        )

    return {
        "status": "success",
        "datos_analiticos": {
            "carga_equivalente_n":       round(carga_equivalente, 2),
            "capacidad_dinamica_c_n":    round(capacidad_dinamica, 2),
            "carga_estatica_min_n":      round(carga_estatica_minima, 2),
            "factor_x":                  X,
            "factor_y":                  round(Y, 3),
            "factor_confiabilidad_a1":   a1,
            "factor_velocidad":          round(factor_velocidad, 3),
            "exponente_p":               p,
        },
        "vida": {
            "vida_L10_millones_rev":     round(vida_nominal_L10 / 1e6, 3),
            "vida_L10_horas":            round(vida_horas_L10, 1),
            "vida_ajustada_millones_rev": round(vida_ajustada / 1e6, 3),
            "vida_ajustada_horas":       round(vida_horas_ajustada, 1),
            "vida_requerida_horas":      vida_requerida_horas,
            "confiabilidad_pct":         confiabilidad_pct,
        },
        "seleccion": {
            "tipo":                      tipo,
            "serie_recomendada":         numero_serie,
            "capacidad_minima_requerida": round(capacidad_dinamica, 0),
            "rpm_operacion":             rpm,
            "velocidad_referencia_rpm":  round(velocidad_referencia, 0),
        }
    }


def _factores_carga_combinada(fr: float, fa: float, tipo: str):
    if fr == 0:
        return 0.0, 1.0

    relacion = fa / fr

    if tipo == "bolas":
        if relacion <= 0.44:
            return 1.0, 0.0
        else:
            return 0.56, 1.31 - (0.44 * relacion)
    else:
        if relacion <= 0.68:
            return 1.0, 0.0
        else:
            return 0.4, 0.4 * (1 / math.tan(math.radians(15)))


def _velocidad_referencia(capacidad: float, tipo: str) -> float:
    if tipo == "bolas":
        return 15000 * (1000 / capacidad) ** 0.3 if capacidad > 0 else 10000
    else:
        return 10000 * (1000 / capacidad) ** 0.3 if capacidad > 0 else 8000


def _factor_velocidad(rpm: float, rpm_ref: float) -> float:
    ratio = rpm / rpm_ref
    if ratio <= 0.5:
        return 1.0
    elif ratio <= 1.0:
        return 1.0 - 0.1 * (ratio - 0.5) / 0.5
    else:
        return max(0.5, 1.0 - 0.3 * math.log10(ratio))


def _seleccionar_serie(capacidad: float, tipo: str) -> str:
    if tipo == "bolas":
        if capacidad < 6000:   return "Serie 200 (ligera)"
        elif capacidad < 15000: return "Serie 300 (media)"
        elif capacidad < 35000: return "Serie 400 (pesada)"
        else:                   return "Serie 400 extra pesada / consultar catálogo"
    else:
        if capacidad < 20000:  return "Serie 302 (cónico ligero)"
        elif capacidad < 60000: return "Serie 303 (cónico medio)"
        else:                   return "Serie 323 (cónico pesado)"


if __name__ == "__main__":
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).parent.parent))

    resultado = calcular_rodamiento(
        fuerza_radial_n=5000,
        fuerza_axial_n=1500,
        rpm=1450,
        vida_requerida_horas=20000,
        confiabilidad_pct=95,
        tipo="bolas"
    )
    print("Analítico:", resultado["datos_analiticos"])
    print("Vida:",      resultado["vida"])
    print("Selección:", resultado["seleccion"])