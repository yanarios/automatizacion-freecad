from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os

# 1. Importamos tus motores de cálculo analítico
from calculos.eje import calcular_eje
from calculos.resorte import calcular_resorte

# 2. Importamos tus motores de modelado 3D automáticos
from modelado.eje_cad import generar_eje_3d
from modelado.resorte_cad import generar_resorte_3d

app = Flask(__name__, static_folder="frontend")
CORS(app)

# --- RUTAS PARA SERVIR TU FRONTEND WEB ---
@app.route("/")
def index():
    return send_from_directory("frontend", "index.html")

@app.route("/<path:filename>")
def static_files(filename):
    return send_from_directory("frontend", filename)


# --- TU FUNCIÓN DE VALIDACIÓN DEFENSIVA ---
def validar_campos_obligatorios(datos, campos_requeridos):
    if not datos:
        return "No se recibieron datos en la petición."
    for campo in campos_requeridos:
        if campo not in datos or datos[campo] is None or str(datos[campo]).strip() == "":
            nombre_lindo = campo.replace("_", " ").capitalize()
            return f"El campo '{nombre_lindo}' es obligatorio."
    return None


# --- APIS DEL ENTORNO PARAMÉTRICO ---

@app.route("/api/calcular/eje", methods=["POST"])
def api_eje():
    try:
        datos = request.json
        
        # Validación de campos
        campos_eje = ["potencia_kw", "rpm", "sy_mpa", "distancia_mm"]
        error_validacion = validar_campos_obligatorios(datos, campos_eje)
        if error_validacion:
            return jsonify({"status": "error", "mensaje": error_validacion}), 400
            
        potencia = float(datos["potencia_kw"])
        rpm = float(datos["rpm"])
        sy = float(datos["sy_mpa"])
        distancia = float(datos["distancia_mm"])
        
        # A. Ejecución del cálculo analítico matemático
        resultado = calcular_eje(
            potencia_kw=potencia,
            rpm=rpm,
            sy_mpa=sy,
            distancia_mm=distancia
        )
        
        # B. Disparador del CAD en segundo plano usando los resultados anteriores
        rutas = generar_eje_3d(resultado["geometria_mm"])
        
        # Adjuntamos el nombre del archivo generado a la respuesta JSON
        resultado["archivo_step"] = os.path.basename(rutas["step"])
        return jsonify(resultado)

    except ValueError:
        return jsonify({"status": "error", "mensaje": "Por favor, ingresá solo números válidos."}), 400
    except Exception as e:
        return jsonify({"status": "error", "mensaje": f"Error en el servidor: {str(e)}"}), 500


@app.route("/api/calcular/resorte", methods=["POST"])
def api_resorte():
    try:
        datos = request.json
        
        # Validación de campos
        campos_resorte = ["fuerza_max_n", "deflexion_mm", "sy_mpa"]
        error_validacion = validar_campos_obligatorios(datos, campos_resorte)
        if error_validacion:
            return jsonify({"status": "error", "mensaje": error_validacion}), 400
        
        fuerza = float(datos["fuerza_max_n"])
        deflexion = float(datos["deflexion_mm"])
        sy = float(datos["sy_mpa"])
        
        # A. Ejecución del cálculo analítico matemático
        resultado = calcular_resorte(
            fuerza_max_n=fuerza,
            deflexion_mm=deflexion,
            sy_mpa=sy
        )
        
        # B. Disparador del CAD en segundo plano usando los resultados anteriores
        rutas = generar_resorte_3d(resultado["geometria_mm"])
        
        resultado["archivo_step"] = os.path.basename(rutas["step"])
        return jsonify(resultado)

    except ValueError:
        return jsonify({"status": "error", "mensaje": "Por favor, ingresá solo números válidos."}), 400
    except Exception as e:
        return jsonify({"status": "error", "mensaje": f"Error en el servidor: {str(e)}"}), 500


@app.route("/api/modelar/eje", methods=["POST"])
def api_modelar_eje():
    try:
        datos = request.json
        rutas = generar_eje_3d(datos)
        return jsonify({"status": "success", "archivo": rutas["step"], "stl": rutas["stl"]})
    except Exception as e:
        return jsonify({"status": "error", "mensaje": str(e)}), 500

@app.route("/api/modelar/resorte", methods=["POST"])
def api_modelar_resorte():
    try:
        datos = request.json
        rutas = generar_resorte_3d(datos)
        return jsonify({"status": "success", "archivo": rutas["step"], "stl": rutas["stl"]})
    except Exception as e:
        return jsonify({"status": "error", "mensaje": str(e)}), 500

@app.route("/salidas/<path:filename>")
def servir_salida(filename):
    ruta_salidas = os.path.join(os.path.dirname(os.path.abspath(__file__)), "salidas")
    return send_from_directory(ruta_salidas, filename)

if __name__ == "__main__":
    app.run(debug=False, port=5000)