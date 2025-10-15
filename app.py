# Restaurant Orders - Console-like (stable, ENTER on text_input)
import streamlit as st

# ===== Datos (idénticos a tu script) =====
menu_items = ["Burger", "Pizza", "Pasta", "Salad", "Soda"]
menu_prices = [5.99, 7.99, 6.49, 4.99, 1.99]
ingredient_options = [
    ["Cheese", "Bacon"],
    ["Extra Cheese", "Olives"],
    ["Chicken", "Veggies"],
    ["Croutons", "Avocado"],
    ["Lemon", "Mint"]
]
ingredient_prices = [
    [0.50, 0.75],
    [0.50, 0.40],
    [1.00, 0.60],
    [0.30, 1.00],
    [0.20, 0.30]
]

# ===== Config mínima =====
st.set_page_config(page_title="Restaurant Orders (Console)", layout="centered")
st.markdown("""
<style>
header, footer {visibility: hidden;}
.console {background:#111;color:#eee;padding:16px;border-radius:8px;
          font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", "Courier New", monospace;
          white-space: pre-wrap; min-height: 340px;}
</style>
""", unsafe_allow_html=True)

st.title("Restaurant Orders (Console-like)")

ss = st.session_state
# Estado
if "orders" not in ss: ss.orders = []
if "mode" not in ss: ss.mode = "menu"            # "menu" | "qty" | "extras" | "final"
if "current_dish" not in ss: ss.current_dish = None  # 0..N-1
if "current_qty" not in ss: ss.current_qty = 0
if "current_extras" not in ss: ss.current_extras = []  # 1..M
if "log" not in ss: ss.log = []
if "cli" not in ss: ss.cli = ""                   # buffer de entrada

def println(s=""):
    ss.log.append(str(s))

def show_menu():
    println("\nRestaurant Menu:")
    for i, (n, p) in enumerate(zip(menu_items, menu_prices), start=1):
        println(f"{i} ) {n} {p} €")
    println("\nWhat dish would you like (enter the number, '0' to exit, or -1 to show the order)?")

def show_order():
    if not ss.orders:
        println("You haven't ordered anything yet.")
        return
    println("\nYour order:")
    println("=============")
    total_cost = 0.0
    for order in ss.orders:
        idx = order[0] - 1
        quantity = order[1]
        extras = order[2]
        unit_price = menu_prices[idx]
        line_cost = quantity * unit_price
        ingredients_cost = 0.0
        for extra in extras:
            ingredients_cost += quantity * ingredient_prices[idx][extra - 1]
        line_cost += ingredients_cost
        total_cost += line_cost
        println(f"- {menu_items[idx]} : {quantity} x {unit_price} + {ingredients_cost} € (ingredients) = {line_cost} €")
    println(f"\nTotal order: {round(total_cost, 2)} €")

def show_extras_prompt():
    d = ss.current_dish
    extras = ingredient_options[d]
    prices = ingredient_prices[d]
    println(f"\nAdditional ingredients for {menu_items[d]} :")
    for i, (e, p) in enumerate(zip(extras, prices), start=1):
        println(f"{i} ) {e} (+ {p} €)")
    println("Enter the number of extra ingredient, or '0' for none or exit:")

def process_command(cmd: str):
    println(f"> {cmd}")  # eco exacto

    try:
        if ss.mode == "menu":
            dish = int(cmd)
            if dish == 0:
                ss.mode = "final"
                println("\nThank you for your visit. We hope to see you again soon!")
                show_order()
            elif dish == -1:
                show_order()
                show_menu()
            elif dish < 0 or dish > len(menu_items):
                println("\nInvalid dish. Try again.")
                show_menu()
            else:
                ss.current_dish = dish - 1
                ss.mode = "qty"
                println(f"How many servings of {menu_items[ss.current_dish]} would you like?")

        elif ss.mode == "qty":
            q = int(cmd)
            if q <= 0:
                println("Quantity must be a positive integer.")
                println(f"How many servings of {menu_items[ss.current_dish]} would you like?")
            else:
                ss.current_qty = q
                ss.current_extras = []
                ss.mode = "extras"
                show_extras_prompt()

        elif ss.mode == "extras":
            x = int(cmd)
            extras_count = len(ingredient_options[ss.current_dish])
            if x == 0:
                # Guardar pedido y volver al menú
                ss.orders.append([ss.current_dish + 1, ss.current_qty, ss.current_extras[:]])
                println("Item added to order.")
                ss.current_dish = None
                ss.current_qty = 0
                ss.current_extras = []
                ss.mode = "menu"
                show_menu()
            elif x < 0 or x > extras_count:
                println("Invalid extra ingredient. Try again.")
                show_extras_prompt()
            else:
                ss.current_extras.append(x)  # 1..M
                name = ingredient_options[ss.current_dish][x - 1]
                println(f"Extra {name} added to the order.")
                println("Enter the number of extra ingredient, or '0' for none or exit:")

        elif ss.mode == "final":
            # Cualquier entrada inicia nueva sesión (igual a cerrar/reabrir)
            ss.orders = []
            ss.mode = "menu"
            ss.current_dish = None
            ss.current_qty = 0
            ss.current_extras = []
            println("\nNew session started.")
            show_menu()

    except ValueError:
        # Mensajes equivalentes a tu CLI
        if ss.mode == "menu":
            println("Please enter a valid integer.")
            show_menu()
        elif ss.mode == "qty":
            println("Please enter a valid integer.")
            println(f"How many servings of {menu_items[ss.current_dish]} would you like?")
        elif ss.mode == "extras":
            println("Please enter a valid integer.")
            show_extras_prompt()

# Primera carga → mostrar menú
if len(ss.log) == 0:
    show_menu()

# Consola
console_text = "\n".join(ss.log[-1200:])
st.markdown(f"<div class='console'>{console_text}</div>", unsafe_allow_html=True)

# Entrada tipo consola (ENTER dispara on_change)
def on_enter():
    cmd = ss.cli.strip()
    ss.cli = ""          # limpiar prompt
    process_command(cmd) # procesa
    st.rerun()           # rerun limpio (API estable)

st.text_input("> ", key="cli", label_visibility="collapsed", on_change=on_enter)
