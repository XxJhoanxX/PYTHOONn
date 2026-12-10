#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Constructor de páginas web por bloques (versión consola).

El usuario elige bloques desde un menú (título, texto, imagen, botón, lista
y color de fondo) y el programa genera una página HTML lista para abrir en el
navegador. También guarda y carga proyectos en formato JSON.

Requisitos: Python 3.8 o superior. Solo usa la librería estándar.
Uso:        python src/app.py
Licencia:   MIT (ver archivo LICENSE)

Cómo agregar un bloque nuevo (ver docs/crear_bloque.md):
  1. Escribir una función que reciba sus datos y devuelva un fragmento de HTML.
  2. Registrarla en el diccionario BLOQUES.
  3. Describir las preguntas que se le hacen al usuario en FORMULARIOS.
"""

import html
import json
import os
import re
import sys

# ---------------------------------------------------------------------------
# Constantes
# ---------------------------------------------------------------------------

ARCHIVO_HTML = "pagina.html"
ARCHIVO_JSON = "proyecto.json"
NOMBRE_POR_DEFECTO = "Mi primera página"
COMANDO_CANCELAR = "/cancelar"

# Carpeta galeria/ junto a src/ (se calcula desde la ubicación de este archivo,
# así funciona sin importar desde qué carpeta se ejecute el programa).
CARPETA_GALERIA = os.path.normpath(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "galeria")
)

# Un color válido es "#" seguido de exactamente 6 dígitos hexadecimales.
PATRON_COLOR = re.compile(r"^#[0-9a-fA-F]{6}$")

# Enlaces que nunca se aceptan porque ejecutarían código en el navegador.
PROTOCOLOS_PELIGROSOS = ("javascript:", "vbscript:", "data:")

# Estilos base de la página exportada.
CSS_BASE = """\
body {
  font-family: Arial, Helvetica, sans-serif;
  background-color: #ffffff;
  color: #222222;
  margin: 0;
  line-height: 1.6;
}
main {
  max-width: 800px;
  margin: 0 auto;
  padding: 24px 16px;
}
img {
  display: block;
  max-width: 100%;
  height: auto;
  margin: 16px 0;
}
.boton {
  display: inline-block;
  padding: 10px 20px;
  margin: 8px 0;
  background-color: #2563eb;
  color: #ffffff;
  text-decoration: none;
  font-weight: bold;
  border-radius: 6px;
}
.boton:hover {
  background-color: #1d4ed8;
}"""


class Cancelado(Exception):
    """Se usa cuando el usuario escribe /cancelar mientras se le piden datos."""


# ---------------------------------------------------------------------------
# Validación de datos
# Cada validador recibe un valor, devuelve el valor limpio o lanza ValueError
# con un mensaje claro. Sirven tanto para lo que escribe el usuario como para
# lo que se lee de un archivo JSON.
# ---------------------------------------------------------------------------

def validar_texto(valor):
    """Texto obligatorio: no puede estar vacío ni ser solo espacios."""
    if not isinstance(valor, str):
        raise ValueError("debe ser un texto")
    limpio = valor.strip()
    if not limpio:
        raise ValueError("no puede estar vacío")
    return limpio


def validar_color(valor):
    """Color en formato #RRGGBB. Se guarda en minúsculas."""
    limpio = validar_texto(valor)
    if not PATRON_COLOR.match(limpio):
        raise ValueError("debe tener el formato #RRGGBB, por ejemplo #f4f4f4")
    return limpio.lower()


def validar_enlace(valor):
    """URL o ruta no vacía. Rechaza javascript:, vbscript: y data:."""
    limpio = validar_texto(valor)
    # Se quitan espacios y caracteres de control para que no se puedan
    # esconder protocolos peligrosos (por ejemplo "java\tscript:").
    compacto = re.sub(r"[\x00-\x20]", "", limpio).lower()
    if compacto.startswith(PROTOCOLOS_PELIGROSOS):
        raise ValueError("no se permiten enlaces javascript:, vbscript: ni data:")
    return limpio


def validar_elementos(valor):
    """Lista de elementos. Acepta 'a, b, c' (texto) o ['a', 'b', 'c'] (JSON)."""
    if isinstance(valor, str):
        partes = valor.split(",")
    elif isinstance(valor, list):
        partes = valor
    else:
        raise ValueError("debe ser una lista de elementos")
    elementos = []
    for parte in partes:
        if not isinstance(parte, str):
            raise ValueError("todos los elementos deben ser texto")
        parte = parte.strip()
        if parte:  # los elementos vacíos (por comas dobles) se descartan
            elementos.append(parte)
    if not elementos:
        raise ValueError("escribe al menos un elemento")
    return elementos


# ---------------------------------------------------------------------------
# Bloques: una función por tipo, cada una devuelve un fragmento de HTML.
# Todo texto del usuario pasa por escapar() para que no rompa la página.
# ---------------------------------------------------------------------------

def escapar(texto):
    """Escapa caracteres especiales de HTML (<, >, &, comillas)."""
    return html.escape(texto, quote=True)


def bloque_titulo(datos):
    return "<h1>{}</h1>".format(escapar(datos["texto"]))


def bloque_texto(datos):
    return "<p>{}</p>".format(escapar(datos["texto"]))


def bloque_imagen(datos):
    return '<img src="{}" alt="{}">'.format(escapar(datos["ruta"]), escapar(datos["alt"]))


def bloque_boton(datos):
    return '<a class="boton" href="{}">{}</a>'.format(
        escapar(datos["enlace"]), escapar(datos["texto"])
    )


def bloque_lista(datos):
    items = "\n".join("  <li>{}</li>".format(escapar(e)) for e in datos["elementos"])
    return "<ul>\n{}\n</ul>".format(items)


def bloque_fondo(datos):
    # El color de fondo no genera contenido: generar_html() lo aplica al <body>.
    return ""


# Registro de bloques: tipo -> función que devuelve el HTML del bloque.
BLOQUES = {
    "titulo": bloque_titulo,
    "texto": bloque_texto,
    "imagen": bloque_imagen,
    "boton": bloque_boton,
    "lista": bloque_lista,
    "fondo": bloque_fondo,
}

# Qué se le pregunta al usuario por cada bloque:
# tipo -> (nombre para el menú, [(campo, pregunta, validador), ...])
FORMULARIOS = {
    "titulo": ("Título", [
        ("texto", "Texto del título", validar_texto),
    ]),
    "texto": ("Texto", [
        ("texto", "Texto del párrafo", validar_texto),
    ]),
    "imagen": ("Imagen", [
        ("ruta", "URL o ruta de la imagen (ej. https://sitio.com/foto.png)", validar_enlace),
        ("alt", "Texto alternativo (describe la imagen)", validar_texto),
    ]),
    "boton": ("Botón", [
        ("texto", "Texto del botón", validar_texto),
        ("enlace", "Enlace del botón (ej. https://github.com)", validar_enlace),
    ]),
    "lista": ("Lista", [
        ("elementos", "Elementos separados por coma (ej. Python, Git, GitHub)", validar_elementos),
    ]),
    "fondo": ("Color de fondo", [
        ("color", "Color en formato #RRGGBB (ej. #f4f4f4)", validar_color),
    ]),
}


# ---------------------------------------------------------------------------
# Proyecto: un diccionario {"nombre": ..., "bloques": [...]}
# ---------------------------------------------------------------------------

def nuevo_proyecto():
    """Crea un proyecto vacío."""
    return {"nombre": NOMBRE_POR_DEFECTO, "bloques": []}


def validar_bloque(bloque, numero):
    """Valida un bloque leído de un JSON y devuelve una copia limpia."""
    if not isinstance(bloque, dict):
        raise ValueError("el bloque {} no tiene el formato correcto".format(numero))
    tipo = bloque.get("tipo")
    if not isinstance(tipo, str) or tipo not in BLOQUES:
        raise ValueError("el bloque {} tiene un tipo desconocido: {!r}".format(numero, tipo))
    limpio = {"tipo": tipo}
    for campo, _pregunta, validador in FORMULARIOS[tipo][1]:
        if campo not in bloque:
            raise ValueError("al bloque {} ({}) le falta el campo '{}'".format(numero, tipo, campo))
        try:
            limpio[campo] = validador(bloque[campo])
        except ValueError as error:
            raise ValueError(
                "bloque {} ({}), campo '{}': {}".format(numero, tipo, campo, error)
            )
    return limpio


def validar_proyecto(datos):
    """Valida el contenido de un JSON y devuelve un proyecto limpio."""
    if not isinstance(datos, dict):
        raise ValueError("el archivo no tiene el formato de un proyecto")
    nombre = datos.get("nombre", NOMBRE_POR_DEFECTO)
    if not isinstance(nombre, str):
        raise ValueError("el campo 'nombre' debe ser un texto")
    nombre = nombre.strip() or NOMBRE_POR_DEFECTO
    bloques = datos.get("bloques")
    if not isinstance(bloques, list):
        raise ValueError("el campo 'bloques' debe ser una lista")
    return {
        "nombre": nombre,
        "bloques": [validar_bloque(b, i) for i, b in enumerate(bloques, start=1)],
    }


# ---------------------------------------------------------------------------
# Generación y exportación de HTML
# ---------------------------------------------------------------------------

def color_de_texto(fondo):
    """Elige texto claro u oscuro para que se lea sobre el color de fondo."""
    rojo, verde, azul = (int(fondo[i:i + 2], 16) for i in (1, 3, 5))
    luminosidad = 0.299 * rojo + 0.587 * verde + 0.114 * azul
    return "#111111" if luminosidad > 140 else "#f5f5f5"


def generar_html(proyecto):
    """Recorre los bloques y arma el texto completo de la página."""
    fragmentos = []
    color_fondo = None
    for bloque in proyecto["bloques"]:
        if bloque["tipo"] == "fondo":
            color_fondo = bloque["color"]  # si hay varios, gana el último
        fragmento = BLOQUES[bloque["tipo"]](bloque)
        if fragmento:
            fragmentos.append(fragmento)

    if color_fondo:
        atributo = ' style="background-color: {}; color: {};"'.format(
            color_fondo, color_de_texto(color_fondo)
        )
    else:
        atributo = ""

    partes = [
        "<!DOCTYPE html>",
        '<html lang="es">',
        "<head>",
        '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        "<title>{}</title>".format(escapar(proyecto["nombre"])),
        "<style>",
        CSS_BASE,
        "</style>",
        "</head>",
        "<body{}>".format(atributo),
        "<main>",
    ]
    partes.extend(fragmentos)
    partes.extend(["</main>", "</body>", "</html>", ""])
    return "\n".join(partes)


def exportar_html(proyecto, ruta):
    """Escribe la página en un archivo (UTF-8) y devuelve su ruta completa."""
    contenido = generar_html(proyecto)
    with open(ruta, "w", encoding="utf-8") as archivo:
        archivo.write(contenido)
    return os.path.abspath(ruta)


# ---------------------------------------------------------------------------
# Guardado y carga de proyectos (JSON)
# ---------------------------------------------------------------------------

def guardar_proyecto(proyecto, ruta):
    """Guarda el proyecto en un archivo JSON (UTF-8) y devuelve su ruta completa."""
    with open(ruta, "w", encoding="utf-8") as archivo:
        json.dump(proyecto, archivo, ensure_ascii=False, indent=2)
        archivo.write("\n")
    return os.path.abspath(ruta)


def cargar_proyecto(ruta):
    """Lee un proyecto desde un JSON. Lanza ValueError si no es válido."""
    # utf-8-sig también acepta archivos guardados con BOM (Bloc de notas).
    with open(ruta, "r", encoding="utf-8-sig") as archivo:
        try:
            datos = json.load(archivo)
        except ValueError as error:
            raise ValueError("el archivo no es un JSON válido ({})".format(error))
    return validar_proyecto(datos)


# ---------------------------------------------------------------------------
# Entrada de datos por consola
# ---------------------------------------------------------------------------

def pedir_dato(pregunta, validador):
    """Pregunta hasta recibir un dato válido. '/cancelar' lanza Cancelado."""
    while True:
        respuesta = input("{}: ".format(pregunta))
        if respuesta.strip().lower() == COMANDO_CANCELAR:
            raise Cancelado()
        try:
            return validador(respuesta)
        except ValueError as error:
            print("  Dato no válido: {}. Intenta de nuevo.".format(error))


def pedir_si_no(pregunta):
    """Pregunta de sí/no. Devuelve True para sí y False para no."""
    while True:
        respuesta = input("{} (s/n): ".format(pregunta)).strip().lower()
        if respuesta in ("s", "si", "sí"):
            return True
        if respuesta in ("n", "no"):
            return False
        print("  Responde con 's' o 'n'.")


def pedir_ruta(mensaje, defecto, extensiones):
    """Pide una ruta de archivo; Enter usa la de por defecto."""
    ruta = input("{} [{}]: ".format(mensaje, defecto)).strip().strip("\"'")
    if not ruta:
        ruta = defecto
    if not ruta.lower().endswith(extensiones):
        ruta += extensiones[0]
    return ruta


def describir_bloque(bloque):
    """Resumen de una línea de un bloque, para mostrarlo en la lista."""
    etiqueta, campos = FORMULARIOS[bloque["tipo"]]
    valores = []
    for campo, _pregunta, _validador in campos:
        valor = bloque[campo]
        if isinstance(valor, list):
            valor = ", ".join(valor)
        valores.append(str(valor))
    resumen = " | ".join(valores)
    if len(resumen) > 60:
        resumen = resumen[:57] + "..."
    return "{}: {}".format(etiqueta, resumen)


# ---------------------------------------------------------------------------
# Acciones del menú
# ---------------------------------------------------------------------------

def mostrar_menu():
    """Imprime las opciones y devuelve la elegida (un número del 1 al 7)."""
    while True:
        print()
        print("=== Constructor de páginas web por bloques ===")
        print("1. Agregar bloque")
        print("2. Ver bloques actuales")
        print("3. Eliminar un bloque")
        print("4. Exportar a {}".format(ARCHIVO_HTML))
        print("5. Guardar proyecto (JSON)")
        print("6. Cargar proyecto (JSON)")
        print("7. Salir")
        eleccion = input("Elige una opción (1-7): ").strip()
        if eleccion in ("1", "2", "3", "4", "5", "6", "7"):
            return int(eleccion)
        print("Opción no válida. Escribe un número del 1 al 7.")


def agregar_bloque(proyecto):
    """Pide el tipo de bloque y sus datos, los valida y lo agrega a la lista.
    Devuelve True si se agregó un bloque."""
    tipos = list(BLOQUES)
    while True:
        print()
        print("Tipos de bloque:")
        for numero, tipo in enumerate(tipos, start=1):
            print("{}. {}".format(numero, FORMULARIOS[tipo][0]))
        print("0. Cancelar")
        eleccion = input("Elige un tipo (0-{}): ".format(len(tipos))).strip()
        if eleccion == "0":
            return False
        if eleccion in [str(n) for n in range(1, len(tipos) + 1)]:
            tipo = tipos[int(eleccion) - 1]
            break
        print("Opción no válida. Escribe un número del 0 al {}.".format(len(tipos)))

    print("(Escribe {} para volver al menú sin agregar nada)".format(COMANDO_CANCELAR))
    bloque = {"tipo": tipo}
    try:
        for campo, pregunta, validador in FORMULARIOS[tipo][1]:
            bloque[campo] = pedir_dato(pregunta, validador)
    except Cancelado:
        print("Bloque cancelado.")
        return False
    proyecto["bloques"].append(bloque)
    print("Bloque agregado: {}".format(describir_bloque(bloque)))
    return True


def ver_bloques(proyecto):
    """Muestra la lista numerada de bloques del proyecto."""
    print()
    print("Proyecto: {}".format(proyecto["nombre"]))
    if not proyecto["bloques"]:
        print("Todavía no hay bloques. Usa la opción 1 para agregar el primero.")
        return
    for numero, bloque in enumerate(proyecto["bloques"], start=1):
        print("{}. {}".format(numero, describir_bloque(bloque)))


def eliminar_bloque(proyecto):
    """Elimina un bloque por su número. Devuelve True si eliminó alguno."""
    if not proyecto["bloques"]:
        print("No hay bloques para eliminar.")
        return False
    ver_bloques(proyecto)
    total = len(proyecto["bloques"])
    while True:
        respuesta = input("Número del bloque a eliminar (0 para cancelar): ").strip()
        try:
            numero = int(respuesta)
        except ValueError:
            print("  Escribe un número entero.")
            continue
        if numero == 0:
            return False
        if 1 <= numero <= total:
            eliminado = proyecto["bloques"].pop(numero - 1)
            print("Bloque eliminado: {}".format(describir_bloque(eliminado)))
            return True
        print("  Elige un número entre 1 y {} (o 0 para cancelar).".format(total))


def menu_exportar(proyecto):
    """Opción 4: genera la página y la escribe en un archivo .html."""
    if not proyecto["bloques"]:
        print("No hay bloques para exportar. Agrega al menos uno con la opción 1.")
        return
    ruta = pedir_ruta("Nombre del archivo HTML", ARCHIVO_HTML, (".html", ".htm"))
    try:
        completa = exportar_html(proyecto, ruta)
    except OSError as error:
        print("No se pudo escribir el archivo: {}".format(error))
        return
    print("Página exportada en: {}".format(completa))
    print("Ábrela con doble clic o arrastrándola al navegador.")
    print("Nota: si usaste imágenes con ruta local, deben estar junto al .html;")
    print("      lo más seguro es usar una URL pública.")


def menu_guardar(proyecto):
    """Opción 5: guarda el proyecto en JSON. Devuelve True si se guardó."""
    nombre = input("Nombre del proyecto [{}]: ".format(proyecto["nombre"])).strip()
    ruta = pedir_ruta("Archivo JSON", ARCHIVO_JSON, (".json",))
    if os.path.exists(ruta) and not pedir_si_no("'{}' ya existe. ¿Sobrescribir?".format(ruta)):
        print("Guardado cancelado.")
        return False
    if nombre:
        proyecto["nombre"] = nombre
    try:
        completa = guardar_proyecto(proyecto, ruta)
    except OSError as error:
        print("No se pudo guardar el archivo: {}".format(error))
        return False
    print("Proyecto guardado en: {}".format(completa))
    return True


def listar_galeria():
    """Devuelve las rutas de los .json de la carpeta galeria/ (ordenadas)."""
    if not os.path.isdir(CARPETA_GALERIA):
        return []
    nombres = sorted(n for n in os.listdir(CARPETA_GALERIA) if n.lower().endswith(".json"))
    return [os.path.join(CARPETA_GALERIA, n) for n in nombres]


def menu_cargar(sin_guardar):
    """Opción 6: carga un proyecto desde JSON.
    Devuelve el proyecto cargado, o None si no se cargó nada."""
    if sin_guardar and not pedir_si_no(
        "Hay cambios sin guardar que se perderán. ¿Cargar de todos modos?"
    ):
        print("Carga cancelada.")
        return None

    ejemplos = listar_galeria()
    if ejemplos:
        print("Proyectos de la galería:")
        for numero, ruta in enumerate(ejemplos, start=1):
            print("{}. {}".format(numero, os.path.basename(ruta)))
        print("Escribe el número de uno de la galería o la ruta de tu archivo.")
    entrada = input("Archivo a cargar [{}]: ".format(ARCHIVO_JSON)).strip().strip("\"'")

    if entrada in [str(n) for n in range(1, len(ejemplos) + 1)]:
        ruta = ejemplos[int(entrada) - 1]
    else:
        if not entrada:
            entrada = ARCHIVO_JSON
        ruta = entrada if entrada.lower().endswith(".json") else entrada + ".json"

    try:
        proyecto = cargar_proyecto(ruta)
    except FileNotFoundError:
        print("No se encontró el archivo '{}'.".format(ruta))
        return None
    except OSError as error:
        print("No se pudo leer el archivo: {}".format(error))
        return None
    except ValueError as error:  # incluye JSON inválido y errores de UnicodeDecode
        print("No se pudo cargar el proyecto: {}".format(error))
        return None
    print("Proyecto '{}' cargado con {} bloque(s).".format(
        proyecto["nombre"], len(proyecto["bloques"])))
    return proyecto


# ---------------------------------------------------------------------------
# Programa principal
# ---------------------------------------------------------------------------

def main():
    """Bucle del menú: se repite hasta que el usuario elige salir."""
    proyecto = nuevo_proyecto()
    sin_guardar = False  # True si hay cambios que no se han guardado en JSON
    print("Bienvenido/a. Crea tu página eligiendo bloques desde el menú.")
    try:
        while True:
            opcion = mostrar_menu()
            if opcion == 1:
                if agregar_bloque(proyecto):
                    sin_guardar = True
            elif opcion == 2:
                ver_bloques(proyecto)
            elif opcion == 3:
                if eliminar_bloque(proyecto):
                    sin_guardar = True
            elif opcion == 4:
                menu_exportar(proyecto)
            elif opcion == 5:
                if menu_guardar(proyecto):
                    sin_guardar = False
            elif opcion == 6:
                cargado = menu_cargar(sin_guardar)
                if cargado is not None:
                    proyecto = cargado
                    sin_guardar = False
            elif opcion == 7:
                if not sin_guardar or pedir_si_no(
                    "Hay cambios sin guardar. ¿Salir de todos modos?"
                ):
                    print("¡Hasta pronto!")
                    break
    except (EOFError, KeyboardInterrupt):
        # Ctrl+C o fin de la entrada: salir sin mostrar un error feo.
        print("\nPrograma terminado.")
    return 0


if __name__ == "__main__":
    sys.exit(main())