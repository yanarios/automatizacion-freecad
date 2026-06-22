from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os

# 1. Importamos tus motores de cálculo analítico
from calculos.eje import calcular_eje
from calculos.resorte import calcular_resorte

# 2. Importamos tus motores de modelado 3D automáticos
from modelado.eje_cad import generar_eje_3d
from modelado.resorte_cad import generar_resorte_3d

from calculos.chaveta import calcular_chaveta
from modelado.chaveta_cad import generar_chaveta_3d

from calculos.engranaje import calcular_engranaje_recto
from modelado.engranaje_cad import generar_engranaje_3d

app = Flask(__name__, static_folder="frontend")
CORS(app)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///automatizacion_cad.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

from database import db, Material, HistorialCalculo
db.init_app(app)


# --- TU FUNCIÓN DE VALIDACIÓN DEFENSIVA ---
def validar_campos_obligatorios(datos, campos_requeridos):
    if not datos:
        return "No se recibieron datos en la petición."
    for campo in campos_requeridos:
        if campo not in datos or datos[campo] is None or str(datos[campo]).strip() == "":
            nombre_lindo = campo.replace("_", " ").capitalize()
            return f"El campo '{nombre_lindo}' es obligatorio."
    return None

@app.route("/api/materiales/<categoria>", methods=["GET"])
def api_materiales(categoria):
    materiales = Material.query.filter_by(categoria=categoria).all()
    return jsonify([m.to_dict() for m in materiales])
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

        historial = HistorialCalculo(
            componente="eje",
            parametros={"potencia_kw": potencia, "rpm": rpm, "sy_mpa": sy, "distancia_mm": distancia},
            resultados=resultado
        )
        db.session.add(historial)
        db.session.commit()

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
        historial = HistorialCalculo(
           componente="resorte",
           parametros={"fuerza_max_n": fuerza, "deflexion_mm": deflexion, "sy_mpa": sy},
           resultados=resultado
        )
        db.session.add(historial)
        db.session.commit()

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

@app.route("/api/historial", methods=["GET"])
def api_historial():
    registros = HistorialCalculo.query.order_by(HistorialCalculo.fecha.desc()).limit(50).all()
    return jsonify([r.to_dict() for r in registros])

@app.route("/salidas/<path:filename>")
def servir_salida(filename):
    ruta_salidas = os.path.join(os.path.dirname(os.path.abspath(__file__)), "salidas")
    return send_from_directory(ruta_salidas, filename)

@app.route("/api/calcular/chaveta", methods=["POST"])
def api_chaveta():
    try:
        datos = request.json
        campos = ["diametro_eje_mm", "torque_nmm", "sy_mpa"]
        error = validar_campos_obligatorios(datos, campos)
        if error:
            return jsonify({"status": "error", "mensaje": error}), 400

        diametro = float(datos["diametro_eje_mm"])
        torque   = float(datos["torque_nmm"])
        sy       = float(datos["sy_mpa"])

        resultado = calcular_chaveta(diametro, torque, sy)
        rutas     = generar_chaveta_3d(resultado["geometria_mm"])
        resultado["archivo_step"] = os.path.basename(rutas["step"])

        historial = HistorialCalculo(
            componente="chaveta",
            parametros={"diametro_eje_mm": diametro, "torque_nmm": torque, "sy_mpa": sy},
            resultados=resultado
        )
        db.session.add(historial)
        db.session.commit()

        return jsonify(resultado)

    except ValueError as e:
        return jsonify({"status": "error", "mensaje": str(e)}), 400
    except Exception as e:
        return jsonify({"status": "error", "mensaje": f"Error en el servidor: {str(e)}"}), 500


@app.route("/api/modelar/chaveta", methods=["POST"])
def api_modelar_chaveta():
    try:
        datos = request.json
        rutas = generar_chaveta_3d(datos)
        return jsonify({"status": "success", "archivo": rutas["step"], "stl": rutas["stl"]})
    except Exception as e:
        return jsonify({"status": "error", "mensaje": str(e)}), 500
    
@app.route("/api/calcular/engranaje", methods=["POST"])
def api_engranaje():
    try:
        datos = request.json
        # Sumamos diametro_agujero a los campos obligatorios
        campos = ["modulo", "dientes_pinon", "relacion_transmision", "potencia_kw", "rpm_entrada", "sy_mpa", "diametro_agujero"]
        error = validar_campos_obligatorios(datos, campos)
        if error:
            return jsonify({"status": "error", "mensaje": error}), 400

        # Le pasamos el dato a la función de cálculo
        resultado = calcular_engranaje_recto(
            modulo=float(datos["modulo"]),
            dientes_pinon=int(datos["dientes_pinon"]),
            relacion_transmision=float(datos["relacion_transmision"]),
            potencia_kw=float(datos["potencia_kw"]),
            rpm_entrada=float(datos["rpm_entrada"]),
            sy_mpa=float(datos["sy_mpa"]),
            diametro_agujero=float(datos["diametro_agujero"]) # <--- AGREGADO
        )

        rutas = generar_engranaje_3d(resultado["geometria_mm"])
        resultado["archivo_step"] = os.path.basename(rutas["step"])

        # Guardamos el dato en SQLite
        historial = HistorialCalculo(
            componente="engranaje",
            parametros={
                "modulo": float(datos["modulo"]),
                "dientes_pinon": int(datos["dientes_pinon"]),
                "relacion_transmision": float(datos["relacion_transmision"]),
                "potencia_kw": float(datos["potencia_kw"]),
                "rpm_entrada": float(datos["rpm_entrada"]),
                "sy_mpa": float(datos["sy_mpa"]),
                "diametro_agujero": float(datos["diametro_agujero"]) # <--- AGREGADO
            },
            resultados=resultado
        )
        db.session.add(historial)
        db.session.commit()

        return jsonify(resultado)

    except ValueError as e:
        return jsonify({"status": "error", "mensaje": str(e)}), 400
    except Exception as e:
        return jsonify({"status": "error", "mensaje": f"Error en el servidor: {str(e)}"}), 500


@app.route("/api/modelar/engranaje", methods=["POST"])
def api_modelar_engranaje():
    try:
        datos = request.json
        rutas = generar_engranaje_3d(datos)
        return jsonify({"status": "success", "archivo": rutas["step"], "stl": rutas["stl"]})
    except Exception as e:
        return jsonify({"status": "error", "mensaje": str(e)}), 500

# --- RUTAS PARA SERVIR TU FRONTEND WEB ---
@app.route("/")
def index():
    return send_from_directory("frontend", "index.html")

@app.route("/<path:filename>")
def static_files(filename):
    return send_from_directory("frontend", filename)

if __name__ == "__main__":
    app.run(debug=False, port=5000)

