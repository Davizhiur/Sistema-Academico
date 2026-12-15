import os
from flask import Flask, render_template, request, redirect, url_for, session

app = Flask(__name__)
# Clave secreta para manejar los datos en la sesión del navegador
app.secret_key = os.environ.get("SECRET_KEY", "clave_secreta_espoch_2026")


def evaluar_estudiante(nombre, mediociclo, finciclo, asistencia, recuperacion=None):
    if asistencia < 75:
        return {
            "nombre": nombre,
            "mediociclo": mediociclo,
            "finciclo": finciclo,
            "asistencia": asistencia,
            "promedio": "-",
            "recuperacion": "-",
            "nota_final": "-",
            "estado": "Reprobado",
            "detalle": "Reprueba por faltas (asistencia menor al 75%)",
        }

    promedio = round((mediociclo + finciclo) / 2, 2)

    if promedio >= 7:
        return {
            "nombre": nombre,
            "mediociclo": mediociclo,
            "finciclo": finciclo,
            "asistencia": asistencia,
            "promedio": promedio,
            "recuperacion": "-",
            "nota_final": promedio,
            "estado": "Aprobado",
            "detalle": "Aprueba con notas de medio ciclo y fin de ciclo",
        }
    elif promedio <= 3.99:
        return {
            "nombre": nombre,
            "mediociclo": mediociclo,
            "finciclo": finciclo,
            "asistencia": asistencia,
            "promedio": promedio,
            "recuperacion": "-",
            "nota_final": promedio,
            "estado": "Reprobado",
            "detalle": "Reprueba por notas de medio ciclo y fin de ciclo (<= 3.99)",
        }
    else:
        # Requiere examen de recuperación (promedio entre 4.00 y 6.99)
        if recuperacion is None:
            return None  # Señal para solicitar la nota de recuperación

        final = round((promedio + recuperacion) / 2, 2)
        if final >= 7:
            estado = "Aprobado"
            detalle = "Aprueba con nota de recuperación"
        else:
            estado = "Reprobado"
            detalle = "Reprueba con nota de recuperación"

        return {
            "nombre": nombre,
            "mediociclo": mediociclo,
            "finciclo": finciclo,
            "asistencia": asistencia,
            "promedio": promedio,
            "recuperacion": recuperacion,
            "nota_final": final,
            "estado": estado,
            "detalle": detalle,
        }


@app.route("/", methods=["GET", "POST"])
def index():
    if "estudiantes" not in session:
        session["estudiantes"] = []

    pendiente_recuperacion = None
    datos_previos = {}

    if request.method == "POST":
        accion = request.form.get("accion")

        if accion == "limpiar":
            session["estudiantes"] = []
            session.modified = True
            return redirect(url_for("index"))

        nombre = request.form.get("nombre", "").strip()
        mediociclo = float(request.form.get("mediociclo", 0))
        finciclo = float(request.form.get("finciclo", 0))
        asistencia = float(request.form.get("asistencia", 0))
        rec_raw = request.form.get("recuperacion", "").strip()
        recuperacion = float(rec_raw) if rec_raw != "" else None

        resultado = evaluar_estudiante(
            nombre, mediociclo, finciclo, asistencia, recuperacion
        )

        if resultado is None:
            # El estudiante quedó entre 4.00 y 6.99 y aún no se ingresa la recuperación
            pendiente_recuperacion = True
            datos_previos = {
                "nombre": nombre,
                "mediociclo": mediociclo,
                "finciclo": finciclo,
                "asistencia": asistencia,
                "promedio": round((mediociclo + finciclo) / 2, 2),
            }
        else:
            estudiantes = session["estudiantes"]
            estudiantes.append(resultado)
            session["estudiantes"] = estudiantes
            session.modified = True
            return redirect(url_for("index"))

    estudiantes = session.get("estudiantes", [])
    total = len(estudiantes)
    aprobados = sum(1 for e in estudiantes if e["estado"] == "Aprobado")
    reprobados = sum(1 for e in estudiantes if e["estado"] == "Reprobado")

    return render_template(
        "index.html",
        estudiantes=estudiantes,
        total=total,
        aprobados=aprobados,
        reprobados=reprobados,
        pendiente_recuperacion=pendiente_recuperacion,
        datos_previos=datos_previos,
    )


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
