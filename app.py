# Restaurant Orders - Console-like (with stock management)
import streamlit as st

# ===== Data =====
menu_names  = ["Burger", "Pizza", "Pasta", "Salad", "Soda"]
menu_prices = [5.99, 7.99, 6.49, 4.99, 1.99]
menu_stock_default = [10, 8, 5, 7, 20]

# ===== Config =====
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

# ===== State =====
if "orders"       not in ss: ss.orders       = []
if "menu_stock"   not in ss: ss.menu_stock   = menu_stock_default[:]
if "mode"         not in ss: ss.mode         = "menu"   # "menu" | "qty" | "final"
if "current_dish" not in ss: ss.current_dish = None
if "log"          not in ss: ss.log          = []
if "cli"          not in ss: ss.cli          = ""


# ===== Helper functions =====

def println(s=""):
    ss.log.append(str(s))

def show_menu():
    println("\nRestaurant Menu:")
    for i in range(len(menu_names)):
        println(f"{i + 1} ) {menu_names[i]}  {menu_prices[i]} €  (stock: {ss.menu_stock[i]})")
    println("\nEnter dish number, '0' to exit, '-1' to see order:")

def show_order():
    if not ss.orders:
        println("You haven't ordered anything yet.")
        return
    println("\nYour order:")
    println("=============")
    total = 0.0
    for order in ss.orders:
        i         = order[0]
        quantity  = order[1]
        line_cost = quantity * menu_prices[i]
        total    += line_cost
        println(f"- {menu_names[i]} : {quantity} x {menu_prices[i]} € = {round(line_cost, 2)} €")
    println(f"\nTotal: {round(total, 2)} €")


# ===== Command processor =====

def process_command(cmd: str):
    println(f"> {cmd}")

    try:
        if ss.mode == "menu":
            choice = int(cmd)

            if choice == 0:
                ss.mode = "final"
                show_order()
                println("\nThank you for your visit. We hope to see you again soon!")

            elif choice == -1:
                show_order()
                show_menu()

            elif choice < 0 or choice > len(menu_names):
                println("Invalid dish. Try again.")
                show_menu()

            elif ss.menu_stock[choice - 1] == 0:
                println(f"Sorry, {menu_names[choice - 1]} is out of stock.")
                show_menu()

            else:
                ss.current_dish = choice - 1
                ss.mode = "qty"
                println(f"How many servings of {menu_names[ss.current_dish]}?")

        elif ss.mode == "qty":
            quantity = int(cmd)

            if quantity <= 0:
                println("Quantity must be a positive integer.")
                println(f"How many servings of {menu_names[ss.current_dish]}?")
            else:
                # Adjust if exceeds stock
                if quantity > ss.menu_stock[ss.current_dish]:
                    println(f"Only {ss.menu_stock[ss.current_dish]} units available. Order adjusted automatically.")
                    quantity = ss.menu_stock[ss.current_dish]

                # Store order and update stock
                ss.orders.append([ss.current_dish, quantity])
                ss.menu_stock[ss.current_dish] -= quantity
                println("Item added to order.")
                ss.current_dish = None
                ss.mode = "menu"
                show_menu()

        elif ss.mode == "final":
            # Reset session
            ss.orders     = []
            ss.menu_stock = menu_stock_default[:]
            ss.mode       = "menu"
            ss.current_dish = None
            println("\nNew session started.")
            show_menu()

    except ValueError:
        if ss.mode == "menu":
            println("Please enter a valid integer.")
            show_menu()
        elif ss.mode == "qty":
            println("Please enter a valid integer.")
            println(f"How many servings of {menu_names[ss.current_dish]}?")


# ===== First load =====
if len(ss.log) == 0:
    show_menu()

# ===== Render console =====
console_text = "\n".join(ss.log[-1200:])
st.markdown(f"<div class='console'>{console_text}</div>", unsafe_allow_html=True)

# ===== Input =====
def on_enter():
    cmd = ss.cli.strip()
    ss.cli = ""
    if cmd:
        process_command(cmd)
    st.rerun()

st.text_input("> ", key="cli", label_visibility="collapsed", on_change=on_enter)