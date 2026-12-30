from rich import print
from rich.console import Console
from rich.table import Table

# Saludo inicial
print("[bold magenta]Buenos días[/bold magenta]")

# Variables con solicitud de input al usuario
precio_base = 8.0
edad = int(input("Introduzca su edad: "))
cantidad_entradas = int(input("Introduzca la cantidad de entradas: "))
presupuesto = float(input("Introduzca su presupuesto: "))

# Porcentaje de descuento según la edad del usuario
if edad < 12:
    porcentaje_descuento = 50
elif edad >= 65:
    porcentaje_descuento = 25
else:
    porcentaje_descuento = 0

# Cálculo del precio final
descuento = precio_base * porcentaje_descuento / 100
precio_entrada = precio_base - descuento
total = precio_entrada * cantidad_entradas

# Tabla de resumen de compra con Rich
console = Console()
console.print("\n[bold magenta]Resumen de compra de entradas de cine[/bold magenta]")

tabla = Table()
tabla.add_column("Concepto")
tabla.add_column("Valor")

tabla.add_row("Edad", f"{edad} años")
tabla.add_row("Cantidad de entradas", f"{cantidad_entradas}")
tabla.add_row("Precio base", f"{precio_base:.2f} EUR")
tabla.add_row("Porcentaje de descuento", f"{porcentaje_descuento}%")
tabla.add_row("Descuento por entrada", f"{descuento:.2f} EUR")
tabla.add_row("Precio final por entrada", f"{precio_entrada:.2f} EUR")
tabla.add_row("Presupuesto", f"{presupuesto:.2f} EUR")
tabla.add_row("Total", f"{total:.2f} EUR")

console.print(tabla)

# Comprobación de si el presupuesto es suficiente o insuficiente
if presupuesto >= total:
    sobra = presupuesto - total
    mensaje = f"Presupuesto suficiente. Sobran {sobra:.2f} EUR."
    console.print(f"[green]{mensaje}[/green]")
else:
    falta = total - presupuesto
    mensaje = f"Presupuesto insuficiente. Faltan {falta:.2f} EUR."
    console.print(f"[red]{mensaje}[/red]")
