from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
import os
from datetime import datetime

app = Flask(__name__)
app.config['SECRET_KEY'] = 'pixzuuu_bank_secret_key_2024'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///pixzuuu_bank.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Database Models
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(120), nullable=False)
    full_name = db.Column(db.String(100), nullable=False)
    balance = db.Column(db.Float, default=0.0)
    card_number = db.Column(db.String(16), unique=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Transaction(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    type = db.Column(db.String(20), nullable=False)  # 'deposit', 'purchase', 'transfer'
    amount = db.Column(db.Float, nullable=False)
    description = db.Column(db.String(200))
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    price = db.Column(db.Float, nullable=False)
    description = db.Column(db.String(500))
    image_url = db.Column(db.String(200))
    stock = db.Column(db.Integer, default=10)
    category = db.Column(db.String(50), default='Electronics')
    rating = db.Column(db.Float, default=4.5)
    reviews_count = db.Column(db.Integer, default=0)
    discount = db.Column(db.Float, default=0.0)
    is_featured = db.Column(db.Boolean, default=False)
    specifications = db.Column(db.Text)

class CartItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('product.id'), nullable=False)
    quantity = db.Column(db.Integer, default=1)
    added_at = db.Column(db.DateTime, default=datetime.utcnow)

class Wishlist(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('product.id'), nullable=False)
    added_at = db.Column(db.DateTime, default=datetime.utcnow)

class Review(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('product.id'), nullable=False)
    rating = db.Column(db.Integer, nullable=False)
    comment = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class ATMLocation(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    address = db.Column(db.String(200), nullable=False)
    city = db.Column(db.String(50), nullable=False)
    lat = db.Column(db.Float)
    lng = db.Column(db.Float)
    is_active = db.Column(db.Boolean, default=True)

class BankTransfer(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    bank_name = db.Column(db.String(50), nullable=False)
    account_number = db.Column(db.String(20), nullable=False)
    account_name = db.Column(db.String(100), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    transaction_type = db.Column(db.String(20), nullable=False)  # 'deposit', 'withdraw'
    status = db.Column(db.String(20), default='pending')  # 'pending', 'completed', 'failed'
    reference_code = db.Column(db.String(20), unique=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    processed_at = db.Column(db.DateTime)

class ShippingAddress(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    address = db.Column(db.Text, nullable=False)
    city = db.Column(db.String(50), nullable=False)
    postal_code = db.Column(db.String(10), nullable=False)
    is_default = db.Column(db.Boolean, default=False)

class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    order_number = db.Column(db.String(20), unique=True, nullable=False)
    total_amount = db.Column(db.Float, nullable=False)
    shipping_cost = db.Column(db.Float, default=0.0)
    courier = db.Column(db.String(20), default='JNE')
    service_type = db.Column(db.String(20), default='REG')
    tracking_number = db.Column(db.String(50))
    status = db.Column(db.String(20), default='pending')  # 'pending', 'paid', 'shipped', 'delivered'
    shipping_address_id = db.Column(db.Integer, db.ForeignKey('shipping_address.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    shipped_at = db.Column(db.DateTime)
    delivered_at = db.Column(db.DateTime)

class OrderItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('order.id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('product.id'), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    price = db.Column(db.Float, nullable=False)

# Routes
@app.route('/')
def welcome():
    return render_template('welcome.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        print(f"DEBUG: Login attempt - Username: '{username}', Password: '{password}'")
        
        user = User.query.filter_by(username=username).first()
        
        if user:
            print(f"DEBUG: User found: {user.username}")
            password_check = check_password_hash(user.password_hash, password)
            print(f"DEBUG: Password check result: {password_check}")
            
            if password_check:
                session['user_id'] = user.id
                session['username'] = user.username
                flash('Login berhasil!', 'success')
                print(f"DEBUG: Login successful, redirecting to dashboard")
                return redirect(url_for('dashboard'))
            else:
                print(f"DEBUG: Password incorrect")
                flash('Username atau password salah!', 'error')
        else:
            print(f"DEBUG: User not found")
            flash('Username atau password salah!', 'error')
    
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        full_name = request.form['full_name']
        
        # Generate card number
        import random
        card_number = ''.join([str(random.randint(0, 9)) for _ in range(16)])
        
        # Check if user already exists
        if User.query.filter_by(username=username).first():
            flash('Username sudah digunakan!', 'error')
            return render_template('register.html')
        
        if User.query.filter_by(email=email).first():
            flash('Email sudah digunakan!', 'error')
            return render_template('register.html')
        
        # Create new user
        user = User(
            username=username,
            email=email,
            password_hash=generate_password_hash(password),
            full_name=full_name,
            card_number=card_number,
            balance=100000.0  # Starting balance
        )
        
        db.session.add(user)
        db.session.commit()
        
        flash('Registrasi berhasil! Silakan login.', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html')

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user = User.query.get(session['user_id'])
    recent_transactions = Transaction.query.filter_by(user_id=user.id).order_by(Transaction.timestamp.desc()).limit(5).all()
    
    return render_template('dashboard.html', user=user, transactions=recent_transactions)

@app.route('/card')
def card():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user = User.query.get(session['user_id'])
    return render_template('card.html', user=user)

@app.route('/topup', methods=['POST'])
def topup():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    amount = float(request.form['amount'])
    user = User.query.get(session['user_id'])
    
    user.balance += amount
    
    # Record transaction
    transaction = Transaction(
        user_id=user.id,
        type='deposit',
        amount=amount,
        description=f'Top up saldo sebesar Rp {amount:,.0f}'
    )
    
    db.session.add(transaction)
    db.session.commit()
    
    flash(f'Saldo berhasil ditambah Rp {amount:,.0f}', 'success')
    return redirect(url_for('dashboard'))

@app.route('/shop')
def shop():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    category = request.args.get('category', '')
    search = request.args.get('search', '')
    sort_by = request.args.get('sort', 'name')
    
    query = Product.query
    
    if category:
        query = query.filter_by(category=category)
    
    if search:
        query = query.filter(Product.name.contains(search))
    
    if sort_by == 'price_low':
        query = query.order_by(Product.price.asc())
    elif sort_by == 'price_high':
        query = query.order_by(Product.price.desc())
    elif sort_by == 'rating':
        query = query.order_by(Product.rating.desc())
    else:
        query = query.order_by(Product.name.asc())
    
    products = query.all()
    user = User.query.get(session['user_id'])
    
    # Get categories for filter
    categories = db.session.query(Product.category).distinct().all()
    categories = [cat[0] for cat in categories]
    
    # Get cart items count
    cart_count = CartItem.query.filter_by(user_id=user.id).count()
    
    return render_template('shop.html', products=products, user=user, categories=categories, 
                         current_category=category, current_search=search, cart_count=cart_count)

@app.route('/buy/<int:product_id>')
def buy_product(product_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user = User.query.get(session['user_id'])
    product = Product.query.get(product_id)
    
    if not product or product.stock <= 0:
        flash('Produk tidak tersedia!', 'error')
        return redirect(url_for('shop'))
    
    if user.balance < product.price:
        flash('Saldo tidak mencukupi!', 'error')
        return redirect(url_for('shop'))
    
    # Process purchase
    user.balance -= product.price
    product.stock -= 1
    
    # Record transaction
    transaction = Transaction(
        user_id=user.id,
        type='purchase',
        amount=product.price,
        description=f'Pembelian {product.name}'
    )
    
    db.session.add(transaction)
    db.session.commit()
    
    flash(f'Berhasil membeli {product.name}!', 'success')
    return redirect(url_for('shop'))

@app.route('/product/<int:product_id>')
def product_detail(product_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    product = Product.query.get_or_404(product_id)
    user = User.query.get(session['user_id'])
    reviews = Review.query.filter_by(product_id=product_id).order_by(Review.created_at.desc()).all()
    
    # Check if in wishlist
    in_wishlist = Wishlist.query.filter_by(user_id=user.id, product_id=product_id).first() is not None
    
    return render_template('product_detail.html', product=product, user=user, reviews=reviews, in_wishlist=in_wishlist)

@app.route('/add_to_cart/<int:product_id>')
def add_to_cart(product_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    product = Product.query.get_or_404(product_id)
    user_id = session['user_id']
    
    # Check if item already in cart
    cart_item = CartItem.query.filter_by(user_id=user_id, product_id=product_id).first()
    
    if cart_item:
        cart_item.quantity += 1
    else:
        cart_item = CartItem(user_id=user_id, product_id=product_id, quantity=1)
        db.session.add(cart_item)
    
    db.session.commit()
    flash(f'{product.name} ditambahkan ke keranjang!', 'success')
    return redirect(url_for('shop'))

@app.route('/cart')
def cart():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user = User.query.get(session['user_id'])
    cart_items = db.session.query(CartItem, Product).join(Product).filter(CartItem.user_id == user.id).all()
    
    total = sum(item.quantity * product.price for item, product in cart_items)
    
    return render_template('cart.html', cart_items=cart_items, user=user, total=total)

@app.route('/update_cart/<int:item_id>/<int:quantity>')
def update_cart(item_id, quantity):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    cart_item = CartItem.query.get_or_404(item_id)
    
    if cart_item.user_id != session['user_id']:
        flash('Akses ditolak!', 'error')
        return redirect(url_for('cart'))
    
    if quantity <= 0:
        db.session.delete(cart_item)
        flash('Item dihapus dari keranjang!', 'success')
    else:
        cart_item.quantity = quantity
        flash('Keranjang diperbarui!', 'success')
    
    db.session.commit()
    return redirect(url_for('cart'))

@app.route('/remove_from_cart/<int:item_id>')
def remove_from_cart(item_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    cart_item = CartItem.query.get_or_404(item_id)
    
    if cart_item.user_id != session['user_id']:
        flash('Akses ditolak!', 'error')
        return redirect(url_for('cart'))
    
    db.session.delete(cart_item)
    db.session.commit()
    flash('Item dihapus dari keranjang!', 'success')
    return redirect(url_for('cart'))

@app.route('/checkout')
def checkout():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user = User.query.get(session['user_id'])
    cart_items = db.session.query(CartItem, Product).join(Product).filter(CartItem.user_id == user.id).all()
    
    if not cart_items:
        flash('Keranjang kosong!', 'error')
        return redirect(url_for('shop'))
    
    # Get user addresses
    addresses = ShippingAddress.query.filter_by(user_id=user.id).all()
    
    # Calculate totals
    subtotal = sum(item.quantity * product.price for item, product in cart_items)
    
    return render_template('checkout.html', user=user, cart_items=cart_items, 
                         addresses=addresses, subtotal=subtotal)

@app.route('/process_checkout', methods=['POST'])
def process_checkout():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user = User.query.get(session['user_id'])
    cart_items = db.session.query(CartItem, Product).join(Product).filter(CartItem.user_id == user.id).all()
    
    if not cart_items:
        flash('Keranjang kosong!', 'error')
        return redirect(url_for('shop'))
    
    # Get form data
    address_id = request.form.get('address_id')
    courier = request.form.get('courier', 'JNE')
    service_type = request.form.get('service_type', 'REG')
    payment_method = request.form.get('payment_method', 'pixzuuu_balance')
    
    # Calculate costs
    subtotal = sum(item.quantity * product.price for item, product in cart_items)
    shipping_cost = float(request.form.get('shipping_cost', 0))
    total = subtotal + shipping_cost
    
    # Apply discount for premium members
    discount = total * 0.02  # 2% discount
    total_after_discount = total - discount
    
    if payment_method == 'pixzuuu_balance' and user.balance < total_after_discount:
        flash('Saldo tidak mencukupi!', 'error')
        return redirect(url_for('checkout'))
    
    # Generate order number
    import random, string
    order_number = 'PXZ' + ''.join(random.choices(string.digits, k=10))
    
    # Create order
    order = Order(
        user_id=user.id,
        order_number=order_number,
        total_amount=total_after_discount,
        shipping_cost=shipping_cost,
        courier=courier,
        service_type=service_type,
        status='paid',
        shipping_address_id=address_id
    )
    db.session.add(order)
    db.session.flush()  # Get order ID
    
    # Create order items
    for cart_item, product in cart_items:
        order_item = OrderItem(
            order_id=order.id,
            product_id=product.id,
            quantity=cart_item.quantity,
            price=product.price
        )
        db.session.add(order_item)
        
        # Update stock
        product.stock -= cart_item.quantity
        
        # Remove from cart
        db.session.delete(cart_item)
    
    # Process payment
    if payment_method == 'pixzuuu_balance':
        user.balance -= total_after_discount
        
        # Create transaction
        transaction = Transaction(
            user_id=user.id,
            type='purchase',
            amount=total_after_discount,
            description=f'Order {order_number} - {len(cart_items)} items'
        )
        db.session.add(transaction)
    
    db.session.commit()
    
    flash(f'Order berhasil dibuat! Nomor order: {order_number}', 'success')
    return redirect(url_for('order_success', order_number=order_number))

@app.route('/order_success/<order_number>')
def order_success(order_number):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user = User.query.get(session['user_id'])
    order = Order.query.filter_by(order_number=order_number, user_id=user.id).first_or_404()
    
    # Get order items with products
    order_items = db.session.query(OrderItem, Product).join(Product).filter(OrderItem.order_id == order.id).all()
    
    # Get shipping address
    shipping_address = ShippingAddress.query.get(order.shipping_address_id)
    
    return render_template('order_success.html', order=order, order_items=order_items, 
                         shipping_address=shipping_address, user=user)

@app.route('/toggle_wishlist/<int:product_id>')
def toggle_wishlist(product_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user_id = session['user_id']
    wishlist_item = Wishlist.query.filter_by(user_id=user_id, product_id=product_id).first()
    
    if wishlist_item:
        db.session.delete(wishlist_item)
        flash('Dihapus dari wishlist!', 'success')
    else:
        wishlist_item = Wishlist(user_id=user_id, product_id=product_id)
        db.session.add(wishlist_item)
        flash('Ditambahkan ke wishlist!', 'success')
    
    db.session.commit()
    return redirect(request.referrer or url_for('shop'))

@app.route('/wishlist')
def wishlist():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user = User.query.get(session['user_id'])
    wishlist_items = db.session.query(Wishlist, Product).join(Product).filter(Wishlist.user_id == user.id).all()
    
    return render_template('wishlist.html', wishlist_items=wishlist_items, user=user)

@app.route('/banking')
def banking():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user = User.query.get(session['user_id'])
    recent_transfers = BankTransfer.query.filter_by(user_id=user.id).order_by(BankTransfer.created_at.desc()).limit(5).all()
    
    return render_template('banking.html', user=user, transfers=recent_transfers)

@app.route('/atm_finder')
def atm_finder():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user = User.query.get(session['user_id'])
    atm_locations = ATMLocation.query.filter_by(is_active=True).all()
    
    return render_template('atm_finder.html', user=user, atm_locations=atm_locations)

@app.route('/deposit', methods=['GET', 'POST'])
def deposit():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        method = request.form['method']
        amount = float(request.form['amount'])
        user = User.query.get(session['user_id'])
        
        if method == 'cash_deposit':
            # Simulasi setor tunai di ATM
            atm_id = request.form.get('atm_id')
            atm = ATMLocation.query.get(atm_id)
            
            user.balance += amount
            transaction = Transaction(
                user_id=user.id,
                type='deposit',
                amount=amount,
                description=f'Setor tunai di ATM {atm.name if atm else "Unknown"}'
            )
            db.session.add(transaction)
            db.session.commit()
            
            flash(f'Setor tunai berhasil! Saldo ditambah Rp {amount:,.0f}', 'success')
            
        elif method == 'bank_transfer':
            # Transfer dari bank lain
            bank_name = request.form['bank_name']
            account_number = request.form['account_number']
            
            # Generate reference code
            import random, string
            ref_code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=10))
            
            bank_transfer = BankTransfer(
                user_id=user.id,
                bank_name=bank_name,
                account_number=account_number,
                account_name=user.full_name,
                amount=amount,
                transaction_type='deposit',
                reference_code=ref_code
            )
            db.session.add(bank_transfer)
            db.session.commit()
            
            flash(f'Permintaan transfer berhasil dibuat! Kode referensi: {ref_code}', 'success')
            
        elif method == 'ewallet':
            # Top-up via e-wallet
            ewallet_type = request.form['ewallet_type']
            
            user.balance += amount
            transaction = Transaction(
                user_id=user.id,
                type='deposit',
                amount=amount,
                description=f'Top-up via {ewallet_type}'
            )
            db.session.add(transaction)
            db.session.commit()
            
            flash(f'Top-up via {ewallet_type} berhasil! Saldo ditambah Rp {amount:,.0f}', 'success')
        
        return redirect(url_for('banking'))
    
    user = User.query.get(session['user_id'])
    atm_locations = ATMLocation.query.filter_by(is_active=True).all()
    return render_template('deposit.html', user=user, atm_locations=atm_locations)

@app.route('/withdraw', methods=['GET', 'POST'])
def withdraw():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        method = request.form['method']
        amount = float(request.form['amount'])
        user = User.query.get(session['user_id'])
        
        if user.balance < amount:
            flash('Saldo tidak mencukupi!', 'error')
            return redirect(url_for('withdraw'))
        
        if method == 'cash_withdraw':
            # Simulasi tarik tunai di ATM
            atm_id = request.form.get('atm_id')
            atm = ATMLocation.query.get(atm_id)
            
            user.balance -= amount
            transaction = Transaction(
                user_id=user.id,
                type='withdraw',
                amount=amount,
                description=f'Tarik tunai di ATM {atm.name if atm else "Unknown"}'
            )
            db.session.add(transaction)
            db.session.commit()
            
            flash(f'Tarik tunai berhasil! Saldo dikurangi Rp {amount:,.0f}', 'success')
            
        elif method == 'bank_transfer':
            # Transfer ke bank lain
            bank_name = request.form['bank_name']
            account_number = request.form['account_number']
            account_name = request.form['account_name']
            
            # Generate reference code
            import random, string
            ref_code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=10))
            
            user.balance -= amount
            
            bank_transfer = BankTransfer(
                user_id=user.id,
                bank_name=bank_name,
                account_number=account_number,
                account_name=account_name,
                amount=amount,
                transaction_type='withdraw',
                reference_code=ref_code,
                status='completed'
            )
            
            transaction = Transaction(
                user_id=user.id,
                type='transfer',
                amount=amount,
                description=f'Transfer ke {bank_name} - {account_number}'
            )
            
            db.session.add(bank_transfer)
            db.session.add(transaction)
            db.session.commit()
            
            flash(f'Transfer berhasil! Kode referensi: {ref_code}', 'success')
        
        return redirect(url_for('banking'))
    
    user = User.query.get(session['user_id'])
    atm_locations = ATMLocation.query.filter_by(is_active=True).all()
    return render_template('withdraw.html', user=user, atm_locations=atm_locations)

@app.route('/shipping_address', methods=['GET', 'POST'])
def shipping_address():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        user_id = session['user_id']
        
        # Set all addresses to non-default if this is default
        if request.form.get('is_default'):
            ShippingAddress.query.filter_by(user_id=user_id).update({'is_default': False})
        
        address = ShippingAddress(
            user_id=user_id,
            name=request.form['name'],
            phone=request.form['phone'],
            address=request.form['address'],
            city=request.form['city'],
            postal_code=request.form['postal_code'],
            is_default=bool(request.form.get('is_default'))
        )
        
        db.session.add(address)
        db.session.commit()
        
        flash('Alamat pengiriman berhasil ditambahkan!', 'success')
        return redirect(url_for('shipping_address'))
    
    user = User.query.get(session['user_id'])
    addresses = ShippingAddress.query.filter_by(user_id=user.id).all()
    return render_template('shipping_address.html', user=user, addresses=addresses)

@app.route('/logout')
def logout():
    session.clear()
    flash('Logout berhasil!', 'success')
    return redirect(url_for('welcome'))

def init_db():
    with app.app_context():
        db.create_all()
        
        # Add sample products if not exist
        if Product.query.count() == 0:
            sample_products = [
                # Smartphones
                Product(name='iPhone 15 Pro Max', price=19000000, description='Smartphone flagship terbaru dari Apple dengan chip A17 Pro, kamera 48MP, dan layar Super Retina XDR 6.7 inci', 
                       image_url='https://images.unsplash.com/photo-1695048133142-1a20484d2569?w=400', category='Smartphone', rating=4.8, reviews_count=1250, discount=5.0, is_featured=True,
                       specifications='Chip A17 Pro • Kamera 48MP • RAM 8GB • Storage 256GB • 5G • Face ID • iOS 17'),
                
                Product(name='Samsung Galaxy S24 Ultra', price=17000000, description='Flagship Android dengan S Pen, kamera 200MP, dan layar Dynamic AMOLED 6.8 inci', 
                       image_url='https://images.unsplash.com/photo-1610945265064-0e34e5519bbf?w=400', category='Smartphone', rating=4.7, reviews_count=890, discount=10.0,
                       specifications='Snapdragon 8 Gen 3 • Kamera 200MP • RAM 12GB • Storage 512GB • S Pen • 5G • Android 14'),
                
                Product(name='Google Pixel 8 Pro', price=13000000, description='Smartphone AI terdepan dengan kamera komputasional terbaik dan Magic Eraser', 
                       image_url='https://images.unsplash.com/photo-1598300042247-d088f8ab3a91?w=400', category='Smartphone', rating=4.6, reviews_count=567, discount=15.0,
                       specifications='Google Tensor G3 • Kamera 50MP • RAM 12GB • Storage 128GB • Magic Eraser • Android 14'),
                
                # Laptops
                Product(name='MacBook Pro 16" M3 Max', price=45000000, description='Laptop profesional dengan chip M3 Max, perfect untuk video editing dan development', 
                       image_url='https://images.unsplash.com/photo-1541807084-5c52b6b3adef?w=400', category='Laptop', rating=4.9, reviews_count=423, is_featured=True,
                       specifications='M3 Max Chip • RAM 36GB • SSD 1TB • Liquid Retina XDR 16" • macOS Sonoma • 22 jam battery'),
                
                Product(name='ASUS ROG Zephyrus G16', price=28000000, description='Gaming laptop tipis dengan RTX 4070, layar OLED 240Hz untuk gaming dan creative work', 
                       image_url='https://images.unsplash.com/photo-1603302576837-37561b2e2302?w=400', category='Laptop', rating=4.5, reviews_count=234, discount=8.0,
                       specifications='Intel Core i9 • RTX 4070 • RAM 32GB • SSD 1TB • OLED 240Hz • Windows 11 • RGB Keyboard'),
                
                Product(name='Dell XPS 13 Plus', price=22000000, description='Ultrabook premium dengan desain minimalis, layar InfinityEdge, dan performa tinggi', 
                       image_url='https://images.unsplash.com/photo-1588872657578-7efd1f1555ed?w=400', category='Laptop', rating=4.4, reviews_count=345,
                       specifications='Intel Core i7 • RAM 16GB • SSD 512GB • 13.4" 4K • Windows 11 • Thunderbolt 4'),
                
                # Audio
                Product(name='AirPods Pro (2nd Gen)', price=3800000, description='Earbuds premium dengan Active Noise Cancellation, Spatial Audio, dan MagSafe charging', 
                       image_url='https://images.unsplash.com/photo-1606220945770-b5b6c2c55bf1?w=400', category='Audio', rating=4.8, reviews_count=2100, discount=12.0, is_featured=True,
                       specifications='H2 Chip • Active Noise Cancellation • Spatial Audio • MagSafe • 6 jam + 24 jam case'),
                
                Product(name='Sony WH-1000XM5', price=4200000, description='Headphone wireless terbaik dengan noise cancellation industry-leading dan kualitas audio premium', 
                       image_url='https://images.unsplash.com/photo-1546435770-a3e426bf472b?w=400', category='Audio', rating=4.7, reviews_count=1567,
                       specifications='30mm Driver • Noise Cancellation • 30 jam battery • Quick Charge • Multipoint • LDAC'),
                
                Product(name='Bose QuietComfort Earbuds', price=3200000, description='True wireless earbuds dengan noise cancellation terdepan dan kenyamanan sepanjang hari', 
                       image_url='https://images.unsplash.com/photo-1590658165737-15a047b2d0b9?w=400', category='Audio', rating=4.5, reviews_count=789, discount=20.0,
                       specifications='Noise Cancellation • 6 jam + 12 jam case • IPX4 • Touch Control • Bose Connect'),
                
                # Tablets
                Product(name='iPad Pro 12.9" M2', price=16000000, description='Tablet profesional dengan chip M2, layar Liquid Retina XDR, dan dukungan Apple Pencil', 
                       image_url='https://images.unsplash.com/photo-1544244015-0df4b3ffc6b0?w=400', category='Tablet', rating=4.8, reviews_count=654, is_featured=True,
                       specifications='M2 Chip • 12.9" Liquid Retina XDR • RAM 8GB • Storage 256GB • Apple Pencil • iPadOS 17'),
                
                Product(name='Samsung Galaxy Tab S9 Ultra', price=14000000, description='Tablet Android premium dengan layar AMOLED 14.6 inci dan S Pen included', 
                       image_url='https://images.unsplash.com/photo-1544244015-0df4b3ffc6b0?w=400', category='Tablet', rating=4.6, reviews_count=432, discount=7.0,
                       specifications='Snapdragon 8 Gen 2 • 14.6" AMOLED • RAM 12GB • Storage 256GB • S Pen • Android 14'),
                
                # Smartwatch
                Product(name='Apple Watch Ultra 2', price=12000000, description='Smartwatch adventure dengan GPS presisi ganda, Action Button, dan tahan air hingga 100m', 
                       image_url='https://images.unsplash.com/photo-1434494878577-86c23bcb06b9?w=400', category='Smartwatch', rating=4.9, reviews_count=876, is_featured=True,
                       specifications='S9 SiP • GPS Presisi Ganda • Action Button • 36 jam battery • 100m Water Resistant • watchOS 10'),
                
                Product(name='Samsung Galaxy Watch 6 Classic', price=5500000, description='Smartwatch premium dengan rotating bezel, health monitoring 24/7, dan battery 40 jam', 
                       image_url='https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=400', category='Smartwatch', rating=4.5, reviews_count=543, discount=15.0,
                       specifications='Exynos W930 • Rotating Bezel • Health Sensors • 40 jam battery • 5ATM + IP68 • Wear OS'),
                
                # Gaming
                Product(name='PlayStation 5 Slim', price=8500000, description='Konsol gaming next-gen dengan SSD ultra-cepat, ray tracing, dan 3D audio', 
                       image_url='https://images.unsplash.com/photo-1606144042614-b2417e99c4e3?w=400', category='Gaming', rating=4.8, reviews_count=1200, discount=5.0,
                       specifications='Custom AMD Zen 2 • RDNA 2 GPU • SSD 1TB • Ray Tracing • 3D Audio • DualSense Controller'),
                
                Product(name='Nintendo Switch OLED', price=4800000, description='Konsol hybrid dengan layar OLED 7 inci, audio enhanced, dan kickstand yang dapat disesuaikan', 
                       image_url='https://images.unsplash.com/photo-1578303512597-81e6cc155b3e?w=400', category='Gaming', rating=4.7, reviews_count=890, discount=10.0,
                       specifications='NVIDIA Custom Tegra • 7" OLED • 64GB Storage • Joy-Con • Dock • Kickstand'),
                
                # Accessories
                Product(name='Magic Keyboard untuk iPad Pro', price=4500000, description='Keyboard premium dengan trackpad, backlit keys, dan floating cantilever design', 
                       image_url='https://images.unsplash.com/photo-1587829741301-dc798b83add3?w=400', category='Accessories', rating=4.6, reviews_count=234,
                       specifications='Backlit Keys • Trackpad • USB-C Pass-through • Floating Design • Kompatibel iPad Pro'),
                
                Product(name='Apple Pencil (2nd Gen)', price=1800000, description='Stylus presisi tinggi dengan magnetic attachment, wireless charging, dan double-tap gesture', 
                       image_url='https://images.unsplash.com/photo-1611532736597-de2d4265fba3?w=400', category='Accessories', rating=4.8, reviews_count=567, discount=8.0,
                       specifications='Magnetic Attachment • Wireless Charging • Double-tap • Pixel-perfect precision • Tilt sensitivity'),
            ]
            
            for product in sample_products:
                db.session.add(product)
            
            db.session.commit()
        
        # Add ATM locations if not exist
        if ATMLocation.query.count() == 0:
            atm_locations = [
                ATMLocation(name='ATM Pixzuuu Mall Taman Anggrek', address='Jl. Letjen S. Parman, Taman Anggrek Mall', city='Jakarta Barat', lat=-6.178306, lng=106.792083),
                ATMLocation(name='ATM Pixzuuu Grand Indonesia', address='Jl. MH Thamrin No. 1, Grand Indonesia Mall', city='Jakarta Pusat', lat=-6.195833, lng=106.823056),
                ATMLocation(name='ATM Pixzuuu Plaza Indonesia', address='Jl. MH Thamrin Kav. 28-30, Plaza Indonesia', city='Jakarta Pusat', lat=-6.192778, lng=106.821944),
                ATMLocation(name='ATM Pixzuuu Senayan City', address='Jl. Asia Afrika No. 19, Senayan City', city='Jakarta Selatan', lat=-6.225833, lng=106.799167),
                ATMLocation(name='ATM Pixzuuu Pondok Indah Mall', address='Jl. Metro Pondok Indah, PIM 1', city='Jakarta Selatan', lat=-6.266944, lng=106.784722),
                ATMLocation(name='ATM Pixzuuu Kelapa Gading', address='Jl. Boulevard Raya, Mall of Indonesia', city='Jakarta Utara', lat=-6.155833, lng=106.907778),
                ATMLocation(name='ATM Pixzuuu Bekasi', address='Jl. Ahmad Yani, Metropolitan Mall Bekasi', city='Bekasi', lat=-6.238889, lng=107.001389),
                ATMLocation(name='ATM Pixzuuu Depok', address='Jl. Margonda Raya, Depok Town Square', city='Depok', lat=-6.391944, lng=106.831944),
                ATMLocation(name='ATM Pixzuuu Tangerang', address='Jl. Jend. Sudirman, Supermall Karawaci', city='Tangerang', lat=-6.190278, lng=106.625833),
                ATMLocation(name='ATM Pixzuuu Bandung', address='Jl. Pasteur, Paris Van Java Mall', city='Bandung', lat=-6.903333, lng=107.613889),
            ]
            
            for atm in atm_locations:
                db.session.add(atm)
            
            db.session.commit()

if __name__ == '__main__':
    init_db()
    app.run(debug=True)
