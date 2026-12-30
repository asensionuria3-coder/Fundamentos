from rich import print
from rich.console import Console
from rich.prompt import IntPrompt, Prompt
from rich.table import Table

# Saludo inicial
print("[bold magenta]Buenos días[/bold magenta]")

console = Console()

# Listas de productos, precios y cantidades

productos = ["Café", "Bocadillo", "Zumo"]
precios = [1.50, 3.00, 2.00]
cantidades = []

# Importe mínimo para obtener descuento y su porcentajae
IMPORTE_MINIMO_DESCUENTO = 10
PORCENTAJE_DESCUENTO = 10

console.print("[bold magenta]PEDIDO DE CAFETERÍA[/bold magenta]")

# Variables con solicitud de input al usuario
nombre_cliente = Prompt.ask("Porfavor, escriba su nombre")

for i in range(len(productos)):
    console.print(f"{productos[i]}: {precios[i]:.2f} EUR")
    cantidad = IntPrompt.ask(f"¿Cuántas unidades de {productos[i]} desea?")
    cantidades.append(cantidad)

# Cálculo del coste total
importes = []
subtotal = 0
for i in range(len(productos)):
    importe = precios[i] * cantidades[i]
    importes.append(importe)
    subtotal += importe

# Aplicación del descuento si el usuario supera el importe mínimo
if subtotal >= IMPORTE_MINIMO_DESCUENTO:
    porcentaje_descuento = PORCENTAJE_DESCUENTO
else:
    porcentaje_descuento = 0

descuento = subtotal * porcentaje_descuento / 100
total = subtotal - descuento

# Recorrer todos lo productos, la tabla recogerá también los que no haya pedido el usuario a coste cero
tabla = Table(title="Resumen de compra de cafetería")
tabla.add_column("Producto", style="cyan")
tabla.add_column("Precio", justify="right")
tabla.add_column("Cantidad", justify="right")
tabla.add_column("Importe", justify="right")
for i in range(len(productos)):
    tabla.add_row(productos[i],
        f"{precios[i]:.2f} EUR",
        str(cantidades[i]),
        f"{importes[i]:.2f} EUR",)

console.print(tabla)
console.print(f"Cliente: {nombre_cliente}", markup=False)
console.print(f"Subtotal: {subtotal:.2f} EUR")
console.print(f"Porcentaje de descuento: {porcentaje_descuento} %")
console.print(f"Descuento: {descuento:.2f} EUR")
console.print(f"[bold]Total: {total:.2f} EUR[/bold]")

# Aplicación final del descuento (o no), según total
if subtotal == 0:
    console.print("[yellow]El carrito está vacío.[/yellow]")
elif porcentaje_descuento > 0:
    console.print(
        f"[green]Se ha aplicado el {PORCENTAJE_DESCUENTO} % de ""descuento.[/green]")
else:
    console.print(
        "[blue]El descuento se aplica a partir de "
        f"{IMPORTE_MINIMO_DESCUENTO} EUR.[/blue]")
    
# Mensaje de despedida
console.print("[bold magenta]¡Gracias por su visita![/bold magenta]")