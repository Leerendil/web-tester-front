from flask import Flask, render_template, request, redirect, url_for, session

app = Flask(__name__)
app.secret_key = 'super_secret_testing_key'

# --- Имитация Базы Данных ---

USERS = {
    "standard_user": "secret_sauce",
    "problem_user": "secret_sauce"
}

INVENTORY = [
    {"id": 1, "name": "Sauce Labs Backpack", "price": 29.99, "desc": "carry.allTheThings() with the sleek, streamlined Sly Pack that melds uncompromising style with unequaled laptop and tablet protection.", "img": "sauce-backpack-1200x1500.jpg"},
    {"id": 2, "name": "Sauce Labs Bike Light", "price": 9.99, "desc": "A red light isn't the desired state in testing but it sure helps when riding your bike at night.", "img": "bike-light-1200x1500.jpg"},
    {"id": 3, "name": "Sauce Labs Bolt T-Shirt", "price": 15.99, "desc": "Get your testing superhero on with the Sauce Labs bolt T-shirt.", "img": "bolt-shirt-1200x1500.jpg"},
    {"id": 4, "name": "Sauce Labs Fleece Jacket", "price": 49.99, "desc": "It's not every day that you come across a midweight quarter-zip fleece jacket capable of handling everything from a relaxing day outdoors to a busy day at the office.", "img": "fleece-jacket-1200x1500.jpg"},
    {"id": 5, "name": "Sauce Labs Onesie", "price": 7.99, "desc": "Rib snap infant onesie for the junior automation engineer in development.", "img": "red-onesie-1200x1500.jpg"},
    {"id": 6, "name": "Test.allTheThings() T-Shirt (Red)", "price": 15.99, "desc": "This classic Sauce Labs t-shirt is perfect to wear when cozying up to your keyboard to automate a few tests.", "img": "red-tatt-1200x1500.jpg"}
]

# --- Вспомогательные функции ---

def get_cart_items():
    """Возвращает список полных объектов товаров, находящихся в корзине"""
    cart_ids = session.get('cart', [])
    return [item for item in INVENTORY if item['id'] in cart_ids]

def get_cart_count():
    """Возвращает количество товаров в корзине"""
    cart = session.get('cart', [])
    return len(cart)

# --- Маршруты (Routes) ---

@app.route('/', methods=['GET', 'POST'])
@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        username = request.form.get('user-name')
        password = request.form.get('password')

        if not username:
            error = "Epic sadface: Username is required"
        elif not password:
            error = "Epic sadface: Password is required"
        elif username == 'locked_out_user':
            error = "Epic sadface: Sorry, this user has been locked out."
        elif username in USERS and USERS[username] == password:
            session['user'] = username
            session['cart'] = []
            return redirect(url_for('inventory_page'))
        else:
            error = "Epic sadface: Username and password do not match any user in this service"
    
    return render_template('login.html', error=error)

@app.route('/inventory.html')
def inventory_page():
    if 'user' not in session:
        return redirect(url_for('login'))
    # ✅ ИСПРАВЛЕНИЕ: Добавлена передача cart_ids в шаблон
    cart_ids = session.get('cart', [])
    return render_template('inventory.html', inventory=INVENTORY, cart_count=get_cart_count(), cart_ids=cart_ids)

@app.route('/add/<int:item_id>')
def add_to_cart(item_id):
    if 'user' not in session:
        return redirect(url_for('login'))
    
    cart = session.get('cart', [])
    cart.append(item_id)
    session['cart'] = cart
    return redirect(url_for('inventory_page'))

# ✅ НОВЫЙ МАРШРУТ: Удаление товара из корзины
@app.route('/remove/<int:item_id>')
def remove_from_cart(item_id):
    if 'user' not in session:
        return redirect(url_for('login'))
    
    cart = session.get('cart', [])
    if item_id in cart:
        cart.remove(item_id)
        session['cart'] = cart
    return redirect(url_for('cart'))

@app.route('/cart')
@app.route('/cart.html')  # ✅ Добавлен альтернативный маршрут
def cart():
    if 'user' not in session:
        return redirect(url_for('login'))
    
    cart_items = get_cart_items()
    return render_template('cart.html', cart_items=cart_items, cart_count=get_cart_count())

@app.route('/checkout-step-one', methods=['GET', 'POST'])
@app.route('/checkout-step-one.html', methods=['GET', 'POST'])  # ✅ Добавлен альтернативный маршрут
def checkout_step_one():
    if 'user' not in session:
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        first_name = request.form.get('first-name')  # ✅ Исправлен ключ формы
        last_name = request.form.get('last-name')    # ✅ Исправлен ключ формы
        postal_code = request.form.get('postal-code') # ✅ Исправлен ключ формы
        
        if not first_name:
            return render_template('checkout_step_one.html', error="Error: First Name is required", cart_count=get_cart_count())
        if not last_name:
            return render_template('checkout_step_one.html', error="Error: Last Name is required", cart_count=get_cart_count())
        if not postal_code:
            return render_template('checkout_step_one.html', error="Error: Postal Code is required", cart_count=get_cart_count())

        return redirect(url_for('checkout_step_two'))
        
    return render_template('checkout_step_one.html', cart_count=get_cart_count())

@app.route('/checkout-step-two')
@app.route('/checkout-step-two.html')  # ✅ Добавлен альтернативный маршрут
def checkout_step_two():
    if 'user' not in session:
        return redirect(url_for('login'))
    
    cart_items = get_cart_items()
    total = sum(item['price'] for item in cart_items)
    tax = round(total * 0.08, 2)
    grand_total = round(total + tax, 2)
    
    return render_template('checkout_step_two.html', 
                           cart_items=cart_items, 
                           total=total, 
                           tax=tax, 
                           grand_total=grand_total,
                           cart_count=get_cart_count())

@app.route('/checkout-complete')
@app.route('/checkout-complete.html')  # ✅ Добавлен альтернативный маршрут
def complete():
    if 'user' not in session:
        return redirect(url_for('login'))
    return render_template('checkout_complete.html', cart_count=0)

@app.route('/finish')
def finish():
    if 'user' not in session:
        return redirect(url_for('login'))
    
    session['cart'] = []
    return redirect(url_for('complete'))

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(debug=True, port=5000)
