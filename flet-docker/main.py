import os

import flet as ft
import requests

# Direccion interna de la API dentro de la red de Docker
API_URL = os.getenv("API_URL", "http://web:5000")


def main(page: ft.Page):
    page.title = "Gestion de Estudiantes"
    page.scroll = ft.ScrollMode.AUTO
    page.padding = 20

    cedula = ft.TextField(label="Cedula", width=200, max_length=10)
    apellidos = ft.TextField(label="Apellidos", width=300)
    nombres = ft.TextField(label="Nombres", width=300)
    telefono = ft.TextField(label="Telefono", width=200)
    direccion = ft.TextField(label="Direccion", width=400)
    edad = ft.TextField(label="Edad", width=100, max_length=3)
    mensaje = ft.Text()

    tabla = ft.DataTable(
        columns=[
            ft.DataColumn(ft.Text("Cedula")),
            ft.DataColumn(ft.Text("Apellidos")),
            ft.DataColumn(ft.Text("Nombres")),
            ft.DataColumn(ft.Text("Telefono")),
            ft.DataColumn(ft.Text("Direccion")),
            ft.DataColumn(ft.Text("Edad")),
        ],
        rows=[],
    )

    def avisar(texto, color):
        mensaje.value = texto
        mensaje.color = color
        page.update()

    def datos_formulario():
        return {
            "cedula": cedula.value.strip(),
            "apellidos": apellidos.value.strip(),
            "nombres": nombres.value.strip(),
            "telefono": telefono.value.strip() or None,
            "direccion": direccion.value.strip() or None,
            "edad": edad.value.strip() or None,
        }

    def respuesta_a_texto(r):
        info = r.json()
        if "errores" in info:
            return ", ".join(info["errores"])
        return info.get("mensaje") or info.get("error", "")

    def limpiar(e=None):
        for campo in (cedula, apellidos, nombres, telefono, direccion, edad):
            campo.value = ""
        cedula.disabled = False
        page.update()

    def seleccionar(est):
        cedula.value = est["cedula"]
        apellidos.value = est["apellidos"]
        nombres.value = est["nombres"]
        telefono.value = est["telefono"] or ""
        direccion.value = est["direccion"] or ""
        edad.value = str(est["edad"]) if est.get("edad") is not None else ""
        cedula.disabled = True  # la cedula no se cambia al editar
        avisar(f"Seleccionado: {est['apellidos']} {est['nombres']}", ft.Colors.BLUE)

    def cargar_tabla():
        try:
            r = requests.get(f"{API_URL}/estudiantes", timeout=5)
            tabla.rows = [
                ft.DataRow(
                    cells=[
                        ft.DataCell(ft.Text(est["cedula"])),
                        ft.DataCell(ft.Text(est["apellidos"])),
                        ft.DataCell(ft.Text(est["nombres"])),
                        ft.DataCell(ft.Text(est["telefono"] or "")),
                        ft.DataCell(ft.Text(est["direccion"] or "")),
                        ft.DataCell(ft.Text(str(est["edad"]) if est.get("edad") is not None else "")),
                    ],
                    on_select_changed=lambda e, est=est: seleccionar(est),
                )
                for est in r.json()
            ]
        except requests.RequestException:
            avisar("No se pudo conectar con la API", ft.Colors.RED)
        page.update()

    def guardar(e):
        try:
            r = requests.post(f"{API_URL}/estudiantes", json=datos_formulario(), timeout=5)
        except requests.RequestException:
            return avisar("No se pudo conectar con la API", ft.Colors.RED)
        avisar(respuesta_a_texto(r), ft.Colors.GREEN if r.status_code == 201 else ft.Colors.RED)
        if r.status_code == 201:
            limpiar()
            cargar_tabla()

    def actualizar(e):
        if not cedula.value.strip():
            return avisar("Seleccione un estudiante de la tabla", ft.Colors.RED)
        try:
            r = requests.put(f"{API_URL}/estudiantes/{cedula.value.strip()}",
                             json=datos_formulario(), timeout=5)
        except requests.RequestException:
            return avisar("No se pudo conectar con la API", ft.Colors.RED)
        avisar(respuesta_a_texto(r), ft.Colors.GREEN if r.status_code == 200 else ft.Colors.RED)
        if r.status_code == 200:
            limpiar()
            cargar_tabla()

    def eliminar(e):
        if not cedula.value.strip():
            return avisar("Seleccione un estudiante de la tabla", ft.Colors.RED)
        try:
            r = requests.delete(f"{API_URL}/estudiantes/{cedula.value.strip()}", timeout=5)
        except requests.RequestException:
            return avisar("No se pudo conectar con la API", ft.Colors.RED)
        avisar(respuesta_a_texto(r), ft.Colors.GREEN if r.status_code == 200 else ft.Colors.RED)
        if r.status_code == 200:
            limpiar()
            cargar_tabla()

    page.add(
        ft.Text("Gestion de Estudiantes", size=26, weight=ft.FontWeight.BOLD),
        ft.Row([cedula, apellidos, nombres], wrap=True),
        ft.Row([telefono, direccion, edad], wrap=True),
        ft.Row(
            [
                ft.ElevatedButton("Guardar", icon=ft.Icons.SAVE, on_click=guardar),
                ft.ElevatedButton("Actualizar", icon=ft.Icons.EDIT, on_click=actualizar),
                ft.ElevatedButton("Eliminar", icon=ft.Icons.DELETE, on_click=eliminar),
                ft.OutlinedButton("Limpiar", icon=ft.Icons.CLEAR, on_click=limpiar),
            ]
        ),
        mensaje,
        ft.Divider(),
        ft.Text("Estudiantes registrados (clic en una fila para editar)", size=18),
        tabla,
    )
    cargar_tabla()


if __name__ == "__main__":
    ft.app(target=main, view=ft.AppView.WEB_BROWSER, host="0.0.0.0", port=8550)
