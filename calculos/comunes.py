# calculos/comunes.py
import math

def calcular_torque(potencia_kw: float, rpm: float) -> float:
    if potencia_kw <= 0:
        raise ValueError("La potencia debe ser mayor a cero.")
    if rpm <= 0:
        raise ValueError("Las RPM deben ser mayores a cero.")
        
    torque = (potencia_kw * 60000) / (2 * math.pi * rpm)
    return round(torque, 2)

def obtener_tension_admisible(limite_fluencia_mpa: float, factor_seguridad: float) -> float:
    if factor_seguridad <= 0:
        raise ValueError("El factor de seguridad debe ser mayor a cero.")
    return round(limite_fluencia_mpa / factor_seguridad, 2)