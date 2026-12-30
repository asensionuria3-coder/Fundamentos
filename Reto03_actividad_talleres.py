from faker import Faker
import pandas as pd
from rich.console import Console
from rich.prompt import Confirm, IntPrompt, Prompt
from rich.table import Table
from pathlib import Path
import os

# Columnas del DataFrame
TIPOS_COLUMNAS = {"id": int, "nombre": str, "email": str, "taller": str}
COLUMNAS = list(TIPOS_COLUMNAS.keys())

# Tupla de talleres porque es inmutable
TALLERES = ("Python", "Robótica", "Impresión 3D")

# Inscripciones ficticias antes de existir el csv
INSCRIPCIONES_INICIALES = 5

# Preparación de la ruta en la memoria de Python
RUTA_CSV = Path(__file__).resolve().parent / "datos_csv" / "talleres.csv"

# Interfaz y operaciones. La clave es lo que escribe el usuario y el valor, el texto la opción de menú
OPCIONES_MENU = {
    "1": "Listar todas las inscripciones",
    "2": "Añadir una inscripción",
    "3": "Filtrar por taller",
    "4": "Dar de baja una inscripción",
    "5": "Guardar los datos en CSV",
    "6": "Recuperar los datos del CSV",
    "0": "Salir",}

console = Console()

# Literalmente mostrar un texto con estilo
def mostrar_literal(texto, estilo):
    console.print(texto, style=estilo, markup=False, highlight=False)

# Generar los datos ficticios con Faker y devolver un DataFrame
def generar_inscripciones(cantidad):
    fake = Faker("es_ES")
    inscripciones = []
    for identificador in range(1, cantidad + 1):
        inscripcion = {
            "id": identificador,
            "nombre": f"{fake.first_name()} {fake.last_name()}",
            "email": fake.email(),
            "taller": fake.random_element(elements=TALLERES),}
        inscripciones.append(inscripcion)
    return pd.DataFrame(inscripciones, columns=COLUMNAS)

# Cargar los datos del CSV y si error de lectura devuelve None
def cargar_datos(ruta):
    try:
        datos = pd.read_csv(
            ruta,
            encoding="utf-8-sig",
            dtype=TIPOS_COLUMNAS,
            keep_default_na=False,)
    except FileNotFoundError:
        console.print("[red]El CSV todavía no existe. Guarda antes los datos.[/]")
        return None
    except (OSError, ValueError) as error:
        mostrar_literal(f"Error lectura csv: {error}", "red")
        return None
# Comprobar que las columnas están bien y los datos son válidos. Y si no, devuleve None
    problema = ""
    if list(datos.columns) != COLUMNAS:
        problema = "columnas incorrectas"
    elif (datos == "").any().any():
        problema = "celdas vacías"
    elif (datos["id"] <= 0).any() or datos["id"].duplicated().any():
        problema = "identificadores no únicos o negativos"
    elif not datos["taller"].isin(TALLERES).all():
        problema = "talleres inválidos"
    if problema:
        console.print(f"[red]Error CSV: {problema}.[/]")
        return None

    console.print(f"[green]Inscripciones cargadas desde el csv: {len(datos)}[/]")
    return datos

# Carga de datos desde csv o generación de ficticias si no existe csv. Si error en CSV, devuelve un DataFrame vacío pero con las columnas correctas
def cargar_datos_iniciales(ruta):
    if not os.path.exists(ruta):
        console.print(
            "[yellow]Error csv, se generan datos ficticios: "
            f"{INSCRIPCIONES_INICIALES} inscripciones ficticias.[/]")
        return generar_inscripciones(INSCRIPCIONES_INICIALES)
# Si el CSV existe, lo carga. Y si no, devuelve un dataframe vacío con el tipo de variable que debería llevar.
    datos = cargar_datos(ruta)
    if datos is None:
        console.print("[yellow]Vacío. Al guardar se sobreescribe el archivo.[/]")
        return pd.DataFrame(columns=COLUMNAS).astype(TIPOS_COLUMNAS)
    return datos

# Guardar los datos en csv. True si lo ha guardado, False si no
def guardar_datos(datos, ruta):
    try:
        os.makedirs(os.path.dirname(ruta), exist_ok=True)
        datos.to_csv(ruta, index=False, encoding="utf-8-sig")
    except OSError as error:
        mostrar_literal(f"Error al guardar: {error}", "red")
        return False

    mostrar_literal(f"Datos guardados en: {ruta}", "green")
    return True

# Muestra los registros recibidos o aviso si vacío.
def mostrar_inscripciones(datos, titulo="Inscripciones"):
    if datos.empty:
        console.print(f"[yellow]{titulo}: sin datos.[/]")
        return

    tabla = Table(title=titulo)
    tabla.add_column("ID", justify="right", style="cyan")
    tabla.add_column("Nombre")
    tabla.add_column("Email")
    tabla.add_column("Taller", style="magenta")

    for _, fila in datos.iterrows():
        tabla.add_row(
            str(fila["id"]), fila["nombre"], fila["email"], fila["taller"])
    console.print(tabla, markup=False)
    console.print(f"Registros mostrados: {len(datos)}")

# Asegurar que se responda la pregunta y precaución contra espacios vacíos
def pedir_texto(mensaje):
    while True:
        texto = Prompt.ask(mensaje).strip()
        if texto != "":
            return texto
        console.print("[red]Este dato es obligatorio.[/]")

# Pregunta por taller y tiene que ser sólo opción válida
def pedir_taller():
    opciones = []
    for numero, taller in enumerate(TALLERES, start=1):
        console.print(f"  {numero}. {taller}")
        opciones.append(str(numero))
    elegido = Prompt.ask("Elige un taller", choices=opciones)
    return TALLERES[int(elegido) - 1]

# ID para inscripción comenzando por 1
def calcular_nuevo_id(datos):
    if datos.empty:
        return 1
    return int(datos["id"].max()) + 1

# Pide texto para registrar datos
def anadir_inscripcion(datos):
    nombre = pedir_texto("Nombre y apellidos")
    email = pedir_texto("Correo electrónico")
    taller = pedir_taller()
    nuevo_id = calcular_nuevo_id(datos)

    nueva = pd.DataFrame([{"id": nuevo_id, "nombre": nombre, "email": email, "taller": taller}])
    actualizados = pd.concat([datos, nueva], ignore_index=True)

    console.print(f"[green]Inscripción añadida con el ID {nuevo_id}.[/]")
    return actualizados

# Filtro por taller
def filtrar_por_taller(datos, taller):
    return datos[datos["taller"] == taller]

# Dar de baja por ID y si no existe da aviso
def eliminar_inscripcion(datos, identificador):
    if identificador not in datos["id"].tolist(): console.print("[yellow]No existe ID " f"{identificador}.[/]")
    return datos
    restantes = datos[datos["id"] != identificador]
    console.print(f"[green]Inscripción {identificador} dada de baja.[/]")
    return restantes

# Sustituir datos por los del csv si el usuario lo desea
def recuperar_datos(datos, ruta):
    confirmado = Confirm.ask(
        "Se sustituirán los datos actuales por los del CSV. ¿Desea continuar?",
        default=False,)
    if not confirmado:
        console.print("[yellow]Cancelado: se conservan los datos actuales.[/]")
        return datos

    recuperados = cargar_datos(ruta)
    if recuperados is None:
        console.print("[yellow]Se conservan los datos actuales.[/]")
        return datos
    return recuperados


# Mostrar menú de opciones
def mostrar_menu():
    console.print("\n[bold blue]Menú de opciones[/]")
    for opcion, descripcion in OPCIONES_MENU.items():
        console.print(f"[bold green]{opcion}.[/] {descripcion}")
    return Prompt.ask("Elija una opción", choices=list(OPCIONES_MENU.keys()))

# Carga datos e interacción ddel usuario con el menú
def main():
    console.print("[bold magenta]---- INSCRIPCIONES A TALLERES ----[/]")
    datos = cargar_datos_iniciales(RUTA_CSV)

    while True:
        opcion = mostrar_menu()

        if opcion == "1":
            mostrar_inscripciones(datos)
        elif opcion == "2":
            datos = anadir_inscripcion(datos)
        elif opcion == "3":
            taller = pedir_taller()
            inscritos = filtrar_por_taller(datos, taller)
            mostrar_inscripciones(inscritos, f"Inscripciones de {taller}")
        elif opcion == "4":
            identificador = IntPrompt.ask("ID de la inscripción a dar de baja")
            datos = eliminar_inscripcion(datos, identificador)
        elif opcion == "5":
            guardar_datos(datos, RUTA_CSV)
        elif opcion == "6":
            datos = recuperar_datos(datos, RUTA_CSV)
        elif opcion == "0":
            quiere_guardar = Confirm.ask(
                "¿Desea guardar los datos antes de salir?", default=True)
            if quiere_guardar and not guardar_datos(datos, RUTA_CSV):
                console.print("[yellow]Puede guardar o salir sin guardar.[/]")
            else:
                console.print("[bold blue]¡Hecho!.[/]")
                break
if __name__ == "__main__":
    main()