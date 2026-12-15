from datetime import datetime, timezone

from extensions import db


class Currency(db.Model):
    __tablename__ = "currencies"

    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(3), unique=True, nullable=False)
    rate = db.Column(db.Numeric(18, 8), nullable=False)

    __table_args__ = (
        db.CheckConstraint(
            "rate > 0 AND rate != 'NaN'::numeric",
            name="ck_currency_rate_positive",
        ),
    )


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)

    username = db.Column(
        db.String(100),
        unique=True,
        nullable=False,
    )

    password_hash = db.Column(
        db.String(255),
        nullable=True,
    )

    role = db.Column(
        db.String(20),
        nullable=False,
        default="user",
        server_default="user",
    )

    default_currency_id = db.Column(
        db.Integer,
        db.ForeignKey("currencies.id", ondelete="RESTRICT"),
        nullable=False,
    )

    default_currency = db.relationship("Currency")

    records = db.relationship(
        "Record",
        back_populates="user",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    categories = db.relationship(
        "Category",
        back_populates="owner",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    __table_args__ = (
        db.CheckConstraint(
            "role IN ('user', 'auditor', 'admin')",
            name="ck_user_role_valid",
        ),
    )


class Category(db.Model):
    __tablename__ = "categories"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)

    owner_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="CASCADE"),
        nullable=True,
        index=True,
    )

    owner = db.relationship(
        "User",
        back_populates="categories",
    )

    records = db.relationship(
        "Record",
        back_populates="category",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    @property
    def is_global(self):
        return self.owner_id is None


class Record(db.Model):
    __tablename__ = "records"

    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )

    category_id = db.Column(
        db.Integer,
        db.ForeignKey("categories.id", ondelete="CASCADE"),
        nullable=False,
    )

    currency_id = db.Column(
        db.Integer,
        db.ForeignKey("currencies.id", ondelete="RESTRICT"),
        nullable=False,
    )

    created_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    amount = db.Column(db.Numeric(18, 2), nullable=False)

    user = db.relationship("User", back_populates="records")
    category = db.relationship("Category", back_populates="records")
    currency = db.relationship("Currency")

    __table_args__ = (
        db.CheckConstraint(
            "amount > 0 AND amount != 'NaN'::numeric",
            name="ck_record_amount_positive",
        ),
    )