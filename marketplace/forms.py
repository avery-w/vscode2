from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, TextAreaField, DecimalField, IntegerField, SelectField, BooleanField, FileField, HiddenField
from wtforms.validators import DataRequired, Email, EqualTo, Length, NumberRange, Optional


class LoginForm(FlaskForm):
    email = StringField("Email", validators=[DataRequired(), Email()])
    password = PasswordField("Password", validators=[DataRequired()])


class RegistrationForm(FlaskForm):
    username = StringField("Username", validators=[DataRequired(), Length(min=3, max=80)])
    email = StringField("Email", validators=[DataRequired(), Email(), Length(max=120)])
    password = PasswordField("Password", validators=[DataRequired(), Length(min=6)])
    confirm_password = PasswordField("Confirm Password", validators=[DataRequired(), EqualTo("password")])
    role = SelectField("Role", choices=[("customer", "Customer"), ("merchant", "Merchant")], default="customer")


class ProductForm(FlaskForm):
    title = StringField("Title", validators=[DataRequired(), Length(max=140)])
    description = TextAreaField("Description", validators=[DataRequired(), Length(max=2000)])
    price = DecimalField("Price", validators=[DataRequired(), NumberRange(min=0)], places=2)
    quantity = IntegerField("Quantity", validators=[DataRequired(), NumberRange(min=0)])
    image = FileField("Product Image", validators=[Optional()])
    active = BooleanField("Active")


class ReviewForm(FlaskForm):
    rating = SelectField("Rating", choices=[(str(i), str(i)) for i in range(1, 6)], validators=[DataRequired()])
    title = StringField("Title", validators=[Optional(), Length(max=140)])
    body = TextAreaField("Review", validators=[DataRequired(), Length(max=2000)])


class CartAddForm(FlaskForm):
    product_id = HiddenField("Product ID", validators=[DataRequired()])
    quantity = IntegerField("Quantity", validators=[DataRequired(), NumberRange(min=1)])


class CheckoutForm(FlaskForm):
    shipping_address = StringField("Shipping Address", validators=[DataRequired(), Length(max=255)])


class MessageForm(FlaskForm):
    recipient_id = HiddenField("Recipient ID", validators=[DataRequired()])
    body = TextAreaField("Message", validators=[DataRequired(), Length(max=2000)])


class ProductSearchForm(FlaskForm):
    query = StringField("Search", validators=[Optional(), Length(max=140)])
    category = StringField("Category", validators=[Optional(), Length(max=80)])
