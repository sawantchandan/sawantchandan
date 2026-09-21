from datetime import date

from flask_wtf import FlaskForm
from wtforms import (
    DateField,
    FloatField,
    SelectField,
    StringField,
    TextAreaField,
)
from wtforms.validators import DataRequired, NumberRange, Optional, Length


class ProductForm(FlaskForm):
    name = StringField("Product Name", validators=[DataRequired(), Length(max=150)])
    code = StringField("Product Code / SKU", validators=[DataRequired(), Length(max=50)])
    unit = StringField("Unit (Pcs, Kg, Box...)", validators=[DataRequired(), Length(max=20)])
    category = StringField("Category", validators=[Optional(), Length(max=100)])
    rate = FloatField("Standard Rate (Rs.)", validators=[Optional(), NumberRange(min=0)], default=0)
    low_stock_threshold = FloatField(
        "Low Stock Alert Level", validators=[Optional(), NumberRange(min=0)], default=0
    )


class ProductionEntryForm(FlaskForm):
    product_id = SelectField("Product", coerce=int, validators=[DataRequired()])
    entry_date = DateField("Date", validators=[DataRequired()], default=date.today)
    movement_type = SelectField(
        "Entry Type",
        choices=[("OPENING", "Opening Stock (previously produced)"), ("PRODUCTION", "New Production")],
        validators=[DataRequired()],
    )
    quantity = FloatField("Quantity Produced", validators=[DataRequired(), NumberRange(min=0.01)])
    reference = StringField("Reference / Batch No.", validators=[Optional(), Length(max=150)])
    notes = TextAreaField("Notes", validators=[Optional(), Length(max=300)])


class SalesEntryForm(FlaskForm):
    product_id = SelectField("Product", coerce=int, validators=[DataRequired()])
    entry_date = DateField("Date", validators=[DataRequired()], default=date.today)
    customer_name = StringField("Customer Name", validators=[DataRequired(), Length(max=150)])
    quantity = FloatField("Quantity Sold", validators=[DataRequired(), NumberRange(min=0.01)])
    rate = FloatField("Rate (Rs.)", validators=[DataRequired(), NumberRange(min=0)])
    reference = StringField("Invoice / Reference No.", validators=[Optional(), Length(max=150)])
    notes = TextAreaField("Notes", validators=[Optional(), Length(max=300)])


class AdjustmentEntryForm(FlaskForm):
    product_id = SelectField("Product", coerce=int, validators=[DataRequired()])
    entry_date = DateField("Date", validators=[DataRequired()], default=date.today)
    direction = SelectField(
        "Adjustment Direction",
        choices=[("IN", "Add to stock"), ("OUT", "Remove from stock")],
        validators=[DataRequired()],
    )
    quantity = FloatField("Quantity", validators=[DataRequired(), NumberRange(min=0.01)])
    notes = TextAreaField(
        "Reason for Adjustment", validators=[DataRequired(), Length(max=300)]
    )
