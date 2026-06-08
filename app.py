from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, session
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'lux-perfume-ultra-secret-key-2024'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///lux_perfume.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'
login_manager.login_message = 'لطفاً ابتدا وارد شوید'
login_manager.login_message_category = 'warning'


# ── Models ────────────────────────────────────────────────────────────────────

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256))
    phone = db.Column(db.String(20))
    address = db.Column(db.Text)
    is_admin = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    cart_items = db.relationship('CartItem', backref='user', lazy=True, cascade='all,delete')
    orders = db.relationship('Order', backref='user', lazy=True)
    reviews = db.relationship('Review', backref='user', lazy=True)
    wishlist = db.relationship('Wishlist', backref='user', lazy=True, cascade='all,delete')

    def set_password(self, pw):
        self.password_hash = generate_password_hash(pw)

    def check_password(self, pw):
        return check_password_hash(self.password_hash, pw)


class Category(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False)
    name_fa = db.Column(db.String(50))
    icon = db.Column(db.String(50))
    products = db.relationship('Product', backref='category', lazy=True)


class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    brand = db.Column(db.String(100), nullable=False)
    price = db.Column(db.Float, nullable=False)
    original_price = db.Column(db.Float)
    description = db.Column(db.Text)
    image_url = db.Column(db.String(600))
    image_url_2 = db.Column(db.String(600))
    image_url_3 = db.Column(db.String(600))
    category_id = db.Column(db.Integer, db.ForeignKey('category.id'))
    stock = db.Column(db.Integer, default=100)
    rating = db.Column(db.Float, default=4.5)
    reviews_count = db.Column(db.Integer, default=0)
    is_featured = db.Column(db.Boolean, default=False)
    is_new = db.Column(db.Boolean, default=False)
    is_bestseller = db.Column(db.Boolean, default=False)
    top_note = db.Column(db.String(200))
    heart_note = db.Column(db.String(200))
    base_note = db.Column(db.String(200))
    size_ml = db.Column(db.Integer)
    gender = db.Column(db.String(20))
    color_hex = db.Column(db.String(10), default='#D4AF37')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    cart_items = db.relationship('CartItem', backref='product', lazy=True)
    order_items = db.relationship('OrderItem', backref='product', lazy=True)
    reviews = db.relationship('Review', backref='product', lazy=True)
    wishlist = db.relationship('Wishlist', backref='product', lazy=True)

    @property
    def discount_pct(self):
        if self.original_price and self.original_price > self.price:
            return int((1 - self.price / self.original_price) * 100)
        return 0


class CartItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('product.id'), nullable=False)
    quantity = db.Column(db.Integer, default=1)


class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    total = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(50), default='pending')
    shipping_name = db.Column(db.String(100))
    shipping_phone = db.Column(db.String(20))
    shipping_address = db.Column(db.Text)
    payment_method = db.Column(db.String(50))
    tracking_code = db.Column(db.String(50))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    items = db.relationship('OrderItem', backref='order', lazy=True)


class OrderItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('order.id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('product.id'), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    price = db.Column(db.Float, nullable=False)


class Review(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('product.id'), nullable=False)
    rating = db.Column(db.Integer, nullable=False)
    comment = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class Wishlist(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('product.id'), nullable=False)


@login_manager.user_loader
def load_user(uid):
    return User.query.get(int(uid))


# ── Helpers ───────────────────────────────────────────────────────────────────

def get_cart_count():
    if current_user.is_authenticated:
        return sum(i.quantity for i in CartItem.query.filter_by(user_id=current_user.id).all())
    return session.get('cart_count', 0)


def get_wishlist_ids():
    if current_user.is_authenticated:
        return [w.product_id for w in Wishlist.query.filter_by(user_id=current_user.id).all()]
    return []


# ── Context processors ────────────────────────────────────────────────────────

@app.context_processor
def inject_globals():
    categories = Category.query.all()
    return {
        'cart_count': get_cart_count(),
        'categories': categories,
        'wishlist_ids': get_wishlist_ids(),
    }


# ── Public Routes ─────────────────────────────────────────────────────────────

@app.route('/')
def index():
    featured = Product.query.filter_by(is_featured=True).limit(6).all()
    new_arrivals = Product.query.filter_by(is_new=True).order_by(Product.created_at.desc()).limit(8).all()
    bestsellers = Product.query.filter_by(is_bestseller=True).limit(4).all()
    categories = Category.query.all()
    return render_template('index.html',
                           featured=featured,
                           new_arrivals=new_arrivals,
                           bestsellers=bestsellers,
                           categories=categories)


@app.route('/products')
def products():
    page = request.args.get('page', 1, type=int)
    category_id = request.args.get('category', type=int)
    gender = request.args.get('gender', '')
    sort = request.args.get('sort', 'newest')
    search = request.args.get('q', '')
    min_price = request.args.get('min_price', 0, type=float)
    max_price = request.args.get('max_price', 99999999, type=float)

    query = Product.query
    if category_id:
        query = query.filter_by(category_id=category_id)
    if gender:
        query = query.filter_by(gender=gender)
    if search:
        query = query.filter(
            (Product.name.ilike(f'%{search}%')) |
            (Product.brand.ilike(f'%{search}%'))
        )
    query = query.filter(Product.price >= min_price, Product.price <= max_price)

    if sort == 'price_asc':
        query = query.order_by(Product.price.asc())
    elif sort == 'price_desc':
        query = query.order_by(Product.price.desc())
    elif sort == 'rating':
        query = query.order_by(Product.rating.desc())
    else:
        query = query.order_by(Product.created_at.desc())

    pagination = query.paginate(page=page, per_page=12, error_out=False)
    return render_template('products.html',
                           products=pagination.items,
                           pagination=pagination,
                           categories=Category.query.all())


@app.route('/product/<int:pid>')
def product_detail(pid):
    product = Product.query.get_or_404(pid)
    related = Product.query.filter(
        Product.category_id == product.category_id,
        Product.id != product.id
    ).limit(4).all()
    reviews = Review.query.filter_by(product_id=pid).order_by(Review.created_at.desc()).all()
    user_reviewed = False
    if current_user.is_authenticated:
        user_reviewed = Review.query.filter_by(user_id=current_user.id, product_id=pid).first() is not None
    return render_template('product_detail.html',
                           product=product,
                           related=related,
                           reviews=reviews,
                           user_reviewed=user_reviewed)


# ── Cart Routes ───────────────────────────────────────────────────────────────

@app.route('/cart')
def cart():
    if current_user.is_authenticated:
        items = CartItem.query.filter_by(user_id=current_user.id).all()
        total = sum(i.product.price * i.quantity for i in items)
        return render_template('cart.html', items=items, total=total)
    return render_template('cart.html', items=[], total=0)


@app.route('/api/cart/add', methods=['POST'])
@login_required
def cart_add():
    data = request.get_json()
    pid = data.get('product_id')
    qty = data.get('quantity', 1)
    product = Product.query.get(pid)
    if not product:
        return jsonify({'success': False, 'message': 'محصول یافت نشد'})
    item = CartItem.query.filter_by(user_id=current_user.id, product_id=pid).first()
    if item:
        item.quantity += qty
    else:
        item = CartItem(user_id=current_user.id, product_id=pid, quantity=qty)
        db.session.add(item)
    db.session.commit()
    count = sum(i.quantity for i in CartItem.query.filter_by(user_id=current_user.id).all())
    return jsonify({'success': True, 'cart_count': count, 'message': 'به سبد خرید اضافه شد'})


@app.route('/api/cart/update', methods=['POST'])
@login_required
def cart_update():
    data = request.get_json()
    item_id = data.get('item_id')
    qty = data.get('quantity', 1)
    item = CartItem.query.get(item_id)
    if not item or item.user_id != current_user.id:
        return jsonify({'success': False})
    if qty <= 0:
        db.session.delete(item)
    else:
        item.quantity = qty
    db.session.commit()
    items = CartItem.query.filter_by(user_id=current_user.id).all()
    total = sum(i.product.price * i.quantity for i in items)
    count = sum(i.quantity for i in items)
    return jsonify({'success': True, 'total': total, 'cart_count': count})


@app.route('/api/cart/remove/<int:iid>', methods=['DELETE'])
@login_required
def cart_remove(iid):
    item = CartItem.query.get(iid)
    if item and item.user_id == current_user.id:
        db.session.delete(item)
        db.session.commit()
    count = sum(i.quantity for i in CartItem.query.filter_by(user_id=current_user.id).all())
    return jsonify({'success': True, 'cart_count': count})


# ── Wishlist ──────────────────────────────────────────────────────────────────

@app.route('/api/wishlist/toggle', methods=['POST'])
@login_required
def wishlist_toggle():
    pid = request.get_json().get('product_id')
    existing = Wishlist.query.filter_by(user_id=current_user.id, product_id=pid).first()
    if existing:
        db.session.delete(existing)
        db.session.commit()
        return jsonify({'success': True, 'added': False})
    db.session.add(Wishlist(user_id=current_user.id, product_id=pid))
    db.session.commit()
    return jsonify({'success': True, 'added': True})


@app.route('/wishlist')
@login_required
def wishlist():
    items = [w.product for w in Wishlist.query.filter_by(user_id=current_user.id).all()]
    return render_template('wishlist.html', items=items)


# ── Checkout & Orders ─────────────────────────────────────────────────────────

@app.route('/checkout', methods=['GET', 'POST'])
@login_required
def checkout():
    items = CartItem.query.filter_by(user_id=current_user.id).all()
    if not items:
        flash('سبد خرید شما خالی است', 'warning')
        return redirect(url_for('cart'))

    total = sum(i.product.price * i.quantity for i in items)
    shipping = 50000 if total < 2000000 else 0

    if request.method == 'POST':
        order = Order(
            user_id=current_user.id,
            total=total + shipping,
            shipping_name=request.form.get('name'),
            shipping_phone=request.form.get('phone'),
            shipping_address=request.form.get('address'),
            payment_method=request.form.get('payment'),
            tracking_code=f'LUX{datetime.utcnow().strftime("%Y%m%d%H%M%S")}'
        )
        db.session.add(order)
        db.session.flush()
        for item in items:
            db.session.add(OrderItem(
                order_id=order.id,
                product_id=item.product_id,
                quantity=item.quantity,
                price=item.product.price
            ))
            db.session.delete(item)
        db.session.commit()
        flash(f'سفارش شما با کد {order.tracking_code} ثبت شد!', 'success')
        return redirect(url_for('order_success', oid=order.id))

    return render_template('checkout.html', items=items, total=total, shipping=shipping)


@app.route('/order/success/<int:oid>')
@login_required
def order_success(oid):
    order = Order.query.get_or_404(oid)
    return render_template('order_success.html', order=order)


@app.route('/orders')
@login_required
def orders():
    user_orders = Order.query.filter_by(user_id=current_user.id).order_by(Order.created_at.desc()).all()
    return render_template('orders.html', orders=user_orders)


# ── Reviews ───────────────────────────────────────────────────────────────────

@app.route('/api/review/add', methods=['POST'])
@login_required
def review_add():
    data = request.get_json()
    pid = data.get('product_id')
    rating = data.get('rating')
    comment = data.get('comment', '')
    existing = Review.query.filter_by(user_id=current_user.id, product_id=pid).first()
    if existing:
        return jsonify({'success': False, 'message': 'قبلاً نظر داده‌اید'})
    review = Review(user_id=current_user.id, product_id=pid, rating=rating, comment=comment)
    db.session.add(review)
    product = Product.query.get(pid)
    all_reviews = Review.query.filter_by(product_id=pid).all()
    product.reviews_count = len(all_reviews) + 1
    product.rating = round((sum(r.rating for r in all_reviews) + rating) / (len(all_reviews) + 1), 1)
    db.session.commit()
    return jsonify({'success': True, 'message': 'نظر شما ثبت شد'})


# ── Auth ──────────────────────────────────────────────────────────────────────

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        user = User.query.filter_by(email=email).first()
        if user and user.check_password(password):
            login_user(user, remember=request.form.get('remember'))
            next_page = request.args.get('next')
            flash(f'خوش آمدید {user.name}!', 'success')
            return redirect(next_page or url_for('index'))
        flash('ایمیل یا رمز عبور اشتباه است', 'danger')
    return render_template('auth/login.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        confirm = request.form.get('confirm_password', '')
        if password != confirm:
            flash('رمز عبور و تکرار آن یکسان نیستند', 'danger')
            return render_template('auth/register.html')
        if User.query.filter_by(email=email).first():
            flash('این ایمیل قبلاً ثبت شده است', 'danger')
            return render_template('auth/register.html')
        user = User(name=name, email=email)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        login_user(user)
        flash('ثبت‌نام موفقیت‌آمیز بود!', 'success')
        return redirect(url_for('index'))
    return render_template('auth/register.html')


@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('با موفقیت خارج شدید', 'info')
    return redirect(url_for('index'))


@app.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    if request.method == 'POST':
        current_user.name = request.form.get('name', current_user.name)
        current_user.phone = request.form.get('phone', current_user.phone)
        current_user.address = request.form.get('address', current_user.address)
        pw = request.form.get('new_password', '')
        if pw:
            current_user.set_password(pw)
        db.session.commit()
        flash('پروفایل بروزرسانی شد', 'success')
    return render_template('profile.html')


# ── Admin ─────────────────────────────────────────────────────────────────────

def admin_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            flash('دسترسی غیرمجاز', 'danger')
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated


@app.route('/admin')
@login_required
@admin_required
def admin_dashboard():
    stats = {
        'products': Product.query.count(),
        'users': User.query.count(),
        'orders': Order.query.count(),
        'revenue': db.session.query(db.func.sum(Order.total)).scalar() or 0,
    }
    recent_orders = Order.query.order_by(Order.created_at.desc()).limit(10).all()
    products = Product.query.order_by(Product.created_at.desc()).all()
    return render_template('admin/dashboard.html', stats=stats, recent_orders=recent_orders, products=products)


@app.route('/admin/product/add', methods=['POST'])
@login_required
@admin_required
def admin_product_add():
    p = Product(
        name=request.form['name'],
        brand=request.form['brand'],
        price=float(request.form['price']),
        original_price=float(request.form.get('original_price') or 0) or None,
        description=request.form.get('description'),
        image_url=request.form.get('image_url'),
        image_url_2=request.form.get('image_url_2'),
        image_url_3=request.form.get('image_url_3'),
        category_id=int(request.form.get('category_id') or 1),
        stock=int(request.form.get('stock', 100)),
        size_ml=int(request.form.get('size_ml', 100)),
        gender=request.form.get('gender', 'unisex'),
        top_note=request.form.get('top_note'),
        heart_note=request.form.get('heart_note'),
        base_note=request.form.get('base_note'),
        color_hex=request.form.get('color_hex', '#D4AF37'),
        is_featured='is_featured' in request.form,
        is_new='is_new' in request.form,
        is_bestseller='is_bestseller' in request.form,
    )
    db.session.add(p)
    db.session.commit()
    flash('محصول اضافه شد', 'success')
    return redirect(url_for('admin_dashboard'))


@app.route('/admin/product/delete/<int:pid>', methods=['POST'])
@login_required
@admin_required
def admin_product_delete(pid):
    p = Product.query.get_or_404(pid)
    db.session.delete(p)
    db.session.commit()
    flash('محصول حذف شد', 'success')
    return redirect(url_for('admin_dashboard'))


@app.route('/admin/order/status', methods=['POST'])
@login_required
@admin_required
def admin_order_status():
    data = request.get_json()
    order = Order.query.get(data.get('order_id'))
    if order:
        order.status = data.get('status')
        db.session.commit()
    return jsonify({'success': True})


# ── Search API ────────────────────────────────────────────────────────────────

@app.route('/api/search')
def api_search():
    q = request.args.get('q', '')
    results = Product.query.filter(
        (Product.name.ilike(f'%{q}%')) | (Product.brand.ilike(f'%{q}%'))
    ).limit(5).all()
    return jsonify([{
        'id': p.id, 'name': p.name, 'brand': p.brand,
        'price': p.price, 'image': p.image_url
    } for p in results])


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, host='0.0.0.0', port=5000)
