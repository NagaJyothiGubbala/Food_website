
from flask import Flask, render_template, request, redirect, url_for, session
import os

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "food-app-demo-secret")

foods = [
    {"id": 1, "name": "Chicken Biryani", "price": 220,
     "category": "Biryani",
     "image": "https://images.unsplash.com/photo-1563379091339-03246963d96c?w=600"},

    {"id": 2, "name": "Veg Pizza", "price": 180,
     "category": "Pizza",
     "image": "https://images.unsplash.com/photo-1513104890138-7c749659a591?w=600"},

    {"id": 3, "name": "Chicken Burger", "price": 150,
     "category": "Burger",
     "image": "https://images.unsplash.com/photo-1568901346375-23c9450c58cd?w=600"},

    {"id": 4, "name": "Masala Dosa", "price": 80,
     "category": "South Indian",
     "image": "https://images.unsplash.com/photo-1589301760014-d929f3979dbc?w=600"},

    {"id": 5, "name": "French Fries", "price": 100,
     "category": "Snacks",
     "image": "https://images.unsplash.com/photo-1573080496219-bb080dd4f877?w=600"},

    {"id": 6, "name": "Chocolate Cake", "price": 120,
     "category": "Dessert",
     "image": "https://images.unsplash.com/photo-1578985545062-69928b1d9587?w=600"},

    {"id": 7, "name": "Veg Fried Rice", "price": 130,
     "category": "Rice",
     "image": "https://images.unsplash.com/photo-1603133872878-684f208fb84b?w=600"},

    {"id": 8, "name": "Chicken Noodles", "price": 160,
     "category": "Noodles",
     "image": "https://images.unsplash.com/photo-1569718212165-3a8278d5f624?w=600"}
]


def get_cart():
    return session.get("cart", {})


def get_cart_items():
    cart = get_cart()
    items = []
    total = 0

    for food in foods:
        quantity = cart.get(str(food["id"]), 0)

        if quantity > 0:
            subtotal = food["price"] * quantity
            items.append({
                **food,
                "quantity": quantity,
                "subtotal": subtotal
            })
            total += subtotal

    return items, total


@app.route("/")
def home():
    search = request.args.get("search", "").strip().lower()

    filtered_foods = [
        food for food in foods
        if search in food["name"].lower()
        or search in food["category"].lower()
    ]

    cart_count = sum(get_cart().values())

    return render_template(
        "index.html",
        foods=filtered_foods,
        cart_count=cart_count,
        search=search
    )


@app.route("/add/<int:food_id>")
def add_to_cart(food_id):
    if not any(food["id"] == food_id for food in foods):
        return redirect(url_for("home"))

    cart = get_cart()
    key = str(food_id)
    cart[key] = cart.get(key, 0) + 1
    session["cart"] = cart

    return redirect(url_for("home"))


@app.route("/cart")
def cart():
    items, total = get_cart_items()
    return render_template("cart.html", items=items, total=total)


@app.route("/update/<int:food_id>/<action>")
def update_cart(food_id, action):
    cart = get_cart()
    key = str(food_id)

    if key in cart:
        if action == "increase":
            cart[key] += 1
        elif action == "decrease":
            cart[key] -= 1
            if cart[key] <= 0:
                cart.pop(key)

    session["cart"] = cart
    return redirect(url_for("cart"))


@app.route("/remove/<int:food_id>")
def remove_from_cart(food_id):
    cart = get_cart()
    cart.pop(str(food_id), None)
    session["cart"] = cart

    return redirect(url_for("cart"))


@app.route("/checkout", methods=["GET", "POST"])
def checkout():
    items, total = get_cart_items()

    if not items:
        return redirect(url_for("cart"))

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        phone = request.form.get("phone", "").strip()
        address = request.form.get("address", "").strip()

        if not name or not phone or not address:
            return render_template(
                "checkout.html",
                items=items,
                total=total,
                error="Please fill in all fields."
            )

        order = {
            "name": name,
            "phone": phone,
            "address": address,
            "items": items,
            "total": total
        }

        session["last_order"] = order
        session["cart"] = {}

        return redirect(url_for("success"))

    return render_template(
        "checkout.html",
        items=items,
        total=total
    )


@app.route("/success")
def success():
    order = session.get("last_order")

    if not order:
        return redirect(url_for("home"))

    return render_template("success.html", order=order)


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000))
    )
