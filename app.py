import os
import time

import psycopg2
import psycopg2.extras
from flask import Flask, jsonify, request

app = Flask(__name__)
app.json.ensure_ascii = False

# Datos de conexion (vienen de docker-compose.yml)
DB_CONFIG = {
    "host": os.getenv("DB_HOST", "db"),
    "port": os.getenv("DB_PORT", "5432"),
    "dbname": os.getenv("DB_NAME", "estudiantes_db"),
    "user": os.getenv("DB_USER", "admin"),
    "password": os.getenv("DB_PASSWORD", "secreto123"),
}


def conectar():
    # Intenta varias veces, porque la base puede tardar en arrancar
    for _ in range(10):
        try:
            return psycopg2.connect(**DB_CONFIG)
        except psycopg2.OperationalError:
            time.sleep(2)
    return psycopg2.connect(**DB_CONFIG)


def validar_estudiante(datos, nuevo=True):
    errores = []
    if not datos:
        return ["No se enviaron datos"]
    campos = ["cedula", "apellidos", "nombres"] if nuevo else ["apellidos", "nombres"]
    for campo in campos:
        if not str(datos.get(campo, "")).strip():
            errores.append(f"El campo {campo} es obligatorio")
    cedula = str(datos.get("cedula", "")).strip()
    if nuevo and cedula and (not cedula.isdigit() or len(cedula) != 10):
        errores.append("La cedula debe tener 10 numeros")
    telefono = str(datos.get("telefono") or "").strip()
    if telefono and not telefono.isdigit():
        errores.append("El telefono solo debe tener numeros")
    edad = datos.get("edad")
    if edad not in (None, ""):
        try:
            edad = int(edad)
            if edad < 1 or edad > 120:
                errores.append("La edad debe estar entre 1 y 120")
        except (TypeError, ValueError):
            errores.append("La edad debe ser un numero")
    return errores


def leer_edad(datos):
    edad = datos.get("edad")
    return None if edad in (None, "") else int(edad)


@app.route("/")
def inicio():
    return jsonify({"mensaje": "API de estudiantes funcionando"})


# GET /estudiantes -> listar todos
@app.route("/estudiantes", methods=["GET"])
def listar():
    with conectar() as con, con.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
        cur.execute("SELECT * FROM estudiantes ORDER BY apellidos, nombres")
        return jsonify(cur.fetchall()), 200


# GET /estudiantes/<cedula> -> consultar uno
@app.route("/estudiantes/<cedula>", methods=["GET"])
def consultar(cedula):
    with conectar() as con, con.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
        cur.execute("SELECT * FROM estudiantes WHERE cedula = %s", (cedula,))
        estudiante = cur.fetchone()
    if not estudiante:
        return jsonify({"error": "Estudiante no encontrado"}), 404
    return jsonify(estudiante), 200


# POST /estudiantes -> crear
@app.route("/estudiantes", methods=["POST"])
def crear():
    datos = request.get_json(silent=True)
    errores = validar_estudiante(datos)
    if errores:
        return jsonify({"errores": errores}), 400
    try:
        with conectar() as con, con.cursor() as cur:
            cur.execute(
                "INSERT INTO estudiantes (cedula, apellidos, nombres, telefono, direccion, edad) "
                "VALUES (%s, %s, %s, %s, %s, %s)",
                (datos["cedula"].strip(), datos["apellidos"].strip(), datos["nombres"].strip(),
                 datos.get("telefono"), datos.get("direccion"), leer_edad(datos)),
            )
    except psycopg2.errors.UniqueViolation:
        return jsonify({"error": "Ya existe un estudiante con esa cedula"}), 409
    return jsonify({"mensaje": "Estudiante creado"}), 201


# PUT /estudiantes/<cedula> -> actualizar
@app.route("/estudiantes/<cedula>", methods=["PUT"])
def actualizar(cedula):
    datos = request.get_json(silent=True)
    errores = validar_estudiante(datos, nuevo=False)
    if errores:
        return jsonify({"errores": errores}), 400
    with conectar() as con, con.cursor() as cur:
        cur.execute(
            "UPDATE estudiantes SET apellidos=%s, nombres=%s, telefono=%s, direccion=%s, edad=%s "
            "WHERE cedula=%s",
            (datos["apellidos"].strip(), datos["nombres"].strip(),
             datos.get("telefono"), datos.get("direccion"), leer_edad(datos), cedula),
        )
        if cur.rowcount == 0:
            return jsonify({"error": "Estudiante no encontrado"}), 404
    return jsonify({"mensaje": "Estudiante actualizado"}), 200


# DELETE /estudiantes/<cedula> -> eliminar
@app.route("/estudiantes/<cedula>", methods=["DELETE"])
def eliminar(cedula):
    with conectar() as con, con.cursor() as cur:
        cur.execute("DELETE FROM estudiantes WHERE cedula = %s", (cedula,))
        if cur.rowcount == 0:
            return jsonify({"error": "Estudiante no encontrado"}), 404
    return jsonify({"mensaje": "Estudiante eliminado"}), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
