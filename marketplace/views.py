import os
from decimal import Decimal
from flask import Blueprint, current_app, flash, redirect, render_template, request, url_for, send_from_directory
from flask_login import current_user, login_required, login_user, logout_user
from werkzeug.utils import secure_filename
from .extensions import db
from .forms import CheckoutForm, LoginForm, MessageForm, ProductForm, ProductSearchForm, RegistrationForm, ReviewForm, CartAddForm
from .models import CartItem, Message, Order, OrderItem, Product, Review, User

main = Blueprint("main", __name__)


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in current_app.config["ALLOWED_EXTENSIONS"]


@main.route("/")
def index():
    form = ProductSearchForm(request.args)
    query = form.query.data or ""
    products = Product.query.filter(Product.active.is_(True))
    if query:
        products = products.filter(Product.title.ilike(f"%{query}%") | Product.description.ilike(f"%{query}%"))
    products = products.order_by(Product.created_at.desc()).limit(24).all()
    return render_template("index.html", products=products, form=form)


@main.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("main.index"))

    form = RegistrationForm()
    if form.validate_on_submit():
        existing = User.query.filter((User.email == form.email.data) | (User.username == form.username.data)).first()
        if existing:
            flash("Email or username already in use.", "danger")
            return render_template("auth/register.html", form=form)

        user = User(email=form.email.data, username=form.username.data, role=form.role.data)
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        flash("Account created. Please log in.", "success")
        return redirect(url_for("main.login"))

    return render_template("auth/register.html", form=form)


@main.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("main.index"))

    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user and user.check_password(form.password.data):
            login_user(user)
            return redirect(request.args.get("next") or url_for("main.index"))
        flash("Invalid email or password.", "danger")
    return render_template("auth/login.html", form=form)


@main.route("/logout")
@login_required
def logout():
    logout_user()
    flash("Logged out successfully.", "success")
    return redirect(url_for("main.index"))


@main.route("/product/<int:product_id>")
def product_detail(product_id):
    product = Product.query.get_or_404(product_id)
    review_form = ReviewForm()
    return render_template("product_detail.html", product=product, review_form=review_form)


@main.route("/merchant/products")
@login_required
def merchant_products():
    if not current_user.is_merchant() and not current_user.is_admin():
        flash("Merchant access required.", "warning")
        return redirect(url_for("main.index"))
    products = Product.query.filter_by(owner=current_user).order_by(Product.created_at.desc()).all()
    return render_template("merchant/products.html", products=products)


@main.route("/merchant/product/new", methods=["GET", "POST"])
@login_required
def new_product():
    if not current_user.is_merchant() and not current_user.is_admin():
        flash("Merchant access required.", "warning")
        return redirect(url_for("main.index"))

    form = ProductForm()
    if form.validate_on_submit():
        filename = None
        image = form.image.data
        if image and allowed_file(image.filename):
            filename = secure_filename(image.filename)
            path = os.path.join(current_app.config["UPLOAD_FOLDER"], filename)
            image.save(path)

        product = Product(
            title=form.title.data,
            description=form.description.data,
            price=form.price.data,
            quantity=form.quantity.data,
            image_filename=filename,
            active=form.active.data,
            owner=current_user,
        )
        db.session.add(product)
        db.session.commit()
        flash("Product listed successfully.", "success")
        return redirect(url_for("main.merchant_products"))

    return render_template("merchant/product_form.html", form=form)


@main.route("/merchant/product/<int:product_id>/edit", methods=["GET", "POST"])
@login_required
def edit_product(product_id):
    product = Product.query.get_or_404(product_id)
    if product.owner != current_user and not current_user.is_admin():
        flash("Unauthorized.", "danger")
        return redirect(url_for("main.index"))

    form = ProductForm(obj=product)
    if form.validate_on_submit():
        product.title = form.title.data
        product.description = form.description.data
        product.price = form.price.data
        product.quantity = form.quantity.data
        product.active = form.active.data

        image = form.image.data
        if image and allowed_file(image.filename):
            filename = secure_filename(image.filename)
            path = os.path.join(current_app.config["UPLOAD_FOLDER"], filename)
            image.save(path)
            product.image_filename = filename

        db.session.commit()
        flash("Product updated.", "success")
        return redirect(url_for("main.merchant_products"))

    return render_template("merchant/product_form.html", form=form, product=product)


@main.route("/cart")
@login_required
def cart():
    cart_items = CartItem.query.filter_by(user=current_user).all()
    form = CheckoutForm()
    total = sum(item.product.price * item.quantity for item in cart_items)
    return render_template("cart.html", cart_items=cart_items, total=total, form=form)


@main.route("/cart/add", methods=["POST"])
@login_required
def add_to_cart():
    form = CartAddForm()
    if form.validate_on_submit():
        product = Product.query.get_or_404(int(form.product_id.data))
        cart_item = CartItem.query.filter_by(user=current_user, product=product).first()
        if cart_item:
            cart_item.quantity += form.quantity.data
        else:
            cart_item = CartItem(user=current_user, product=product, quantity=form.quantity.data)
            db.session.add(cart_item)
        db.session.commit()
        flash("Product added to cart.", "success")
    else:
        flash("Could not add product to cart.", "danger")
    return redirect(url_for("main.cart"))


@main.route("/cart/remove/<int:item_id>")
@login_required
def remove_cart_item(item_id):
    item = CartItem.query.get_or_404(item_id)
    if item.user != current_user:
        flash("Unauthorized.", "danger")
        return redirect(url_for("main.cart"))

    db.session.delete(item)
    db.session.commit()
    flash("Item removed from cart.", "success")
    return redirect(url_for("main.cart"))


@main.route("/checkout", methods=["POST"])
@login_required
def checkout():
    form = CheckoutForm()
    cart_items = CartItem.query.filter_by(user=current_user).all()
    if not cart_items:
        flash("Your cart is empty.", "warning")
        return redirect(url_for("main.cart"))

    if form.validate_on_submit():
        total = sum(item.product.price * item.quantity for item in cart_items)
        order = Order(
            buyer=current_user,
            total_amount=total,
            shipping_address=form.shipping_address.data,
            status="Pending",
        )
        db.session.add(order)
        for item in cart_items:
            order_item = OrderItem(
                order=order,
                product=item.product,
                quantity=item.quantity,
                unit_price=item.product.price,
            )
            db.session.add(order_item)
            item.product.quantity -= item.quantity
            db.session.delete(item)
        db.session.commit()
        flash("Checkout complete. Order placed.", "success")
        return redirect(url_for("main.order_detail", order_id=order.id))

    return redirect(url_for("main.cart"))


@main.route("/order/<int:order_id>")
@login_required
def order_detail(order_id):
    order = Order.query.get_or_404(order_id)
    if order.buyer != current_user and not current_user.is_admin():
        flash("Unauthorized.", "danger")
        return redirect(url_for("main.index"))
    return render_template("order_detail.html", order=order)


@main.route("/orders")
@login_required
def orders():
    orders = Order.query.filter_by(buyer=current_user).order_by(Order.created_at.desc()).all()
    return render_template("orders.html", orders=orders)


@main.route("/messages")
@login_required
def messages():
    inbox = Message.query.filter_by(recipient=current_user).order_by(Message.created_at.desc()).all()
    sent = Message.query.filter_by(sender=current_user).order_by(Message.created_at.desc()).all()
    form = MessageForm()
    return render_template("messages.html", inbox=inbox, sent=sent, form=form)


@main.route("/messages/send", methods=["POST"])
@login_required
def send_message():
    form = MessageForm()
    if form.validate_on_submit():
        recipient = User.query.get_or_404(int(form.recipient_id.data))
        message = Message(sender=current_user, recipient=recipient, body=form.body.data)
        db.session.add(message)
        db.session.commit()
        flash("Message sent.", "success")
    else:
        flash("Could not send message.", "danger")
    return redirect(url_for("main.messages"))


@main.route("/admin")
@login_required
def admin_dashboard():
    if not current_user.is_admin():
        flash("Administrator access required.", "warning")
        return redirect(url_for("main.index"))

    total_users = User.query.count()
    total_products = Product.query.count()
    total_orders = Order.query.count()
    total_revenue = db.session.query(db.func.coalesce(db.func.sum(Order.total_amount), 0)).scalar()
    latest_orders = Order.query.order_by(Order.created_at.desc()).limit(10).all()
    return render_template(
        "admin/dashboard.html",
        total_users=total_users,
        total_products=total_products,
        total_orders=total_orders,
        total_revenue=total_revenue,
        latest_orders=latest_orders,
    )


@main.route("/uploads/<path:filename>")
def uploaded_file(filename):
    return send_from_directory(current_app.config["UPLOAD_FOLDER"], filename)
