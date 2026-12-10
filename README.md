![Banner del Proyecto](img/banner.png)

# Constructor de páginas web por bloques

> Herramienta de consola en Python que permite armar una página web sencilla agregando bloques (como títulos y otros elementos) desde un menú, sin escribir HTML a mano. Está pensada para estudiantes que quieren entender cómo se construye una página y obtener un archivo `.html` listo para abrir en el navegador.

## Captura en acción

![Demostración del programa](img/demo.png)

## Funcionalidades principales

- Agrega bloques a la página eligiendo el tipo desde un menú interactivo y escribiendo su contenido.
- Muestra la lista de bloques actuales y permite eliminar el que no se necesite.
- Exporta el resultado a un archivo `pagina.html` que se abre directamente en el navegador.
- Guarda el proyecto en un archivo JSON y lo vuelve a cargar para seguir editándolo después.
- Valida las opciones del menú y permite cancelar una acción con `/cancelar`.

## Requisitos e instalación

Necesitas tener instalado **Python 3.8+** y **Git**. El programa usa solo la librería estándar de Python, por lo que no hay que instalar nada más.

```bash
# 1. Clona este repositorio
git clone https://github.com/XxJhoanxX/PYTHOONn.git

# 2. Entra a la carpeta del proyecto
cd PYTHOONn

# 3. Ejecuta la aplicación
python src/app.py
```

## Cómo se usa

1. Elige la opción **1** para agregar un bloque y selecciona su tipo.
2. Usa la opción **2** para revisar los bloques que llevas.
3. Con la opción **4** se genera `pagina.html`; ábrelo en tu navegador.
4. Las opciones **5** y **6** guardan y cargan tu proyecto en formato JSON.

Para crear un tipo de bloque nuevo, consulta la guía en [docs/crear_bloque.md](docs/crear_bloque.md).

## Ecosistema Open Source utilizado

- **Lenguaje:** Python 3 (solo librería estándar)
- **Entorno / Terminal:** Git Bash + Visual Studio Code
- **Control de versiones:** Git y GitHub
- **Diseño y documentación:** GIMP y LibreOffice Writer

## ¿Cómo contribuir?

¡Las contribuciones de la comunidad son bienvenidas!

1. Abre un **Issue** describiendo el error encontrado o la mejora propuesta.
2. Haz un **Fork** del repositorio y crea una rama nueva (`git checkout -b mejora-ejemplo`).
3. Realiza tus cambios con commits claros y envía un **Pull Request** explicando qué modificaste.

## Licencia

Este proyecto se distribuye bajo la licencia **MIT**. Consulta el archivo [LICENSE](LICENSE).

**¿Por qué elegimos esta licencia?** Elegimos MIT porque es permisiva: permite que cualquiera use, modifique y comparta la herramienta, incluso en proyectos cerrados, siempre que conserve el aviso de copyright y la licencia. Al ser una herramienta educativa, queremos la mayor adopción posible.

## Autores

- **Jhoan Solís** — [@XxJhoanxX](https://github.com/XxJhoanxX)
- **[Nombre de tu pareja]** — [@usuario-github](https://github.com/usuario-github)

*Proyecto desarrollado para la asignatura Software de Código Abierto — Ingeniería de Software (4.º Semestre), IUDC.*
