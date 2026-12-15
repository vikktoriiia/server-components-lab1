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


class Category(db.Model):
    __tablename__ = "categories"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)

    owner_id = db.Column(
        db.Integer,
        nullable=True,
        index=True,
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


class Account(db.Model):
    __tablename__ = "accounts"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)

    user_id = db.Column(
        db.Integer,
        nullable=False,
        index=True,
    )

    currency_id = db.Column(
        db.Integer,
        db.ForeignKey("currencies.id", ondelete="RESTRICT"),
        nullable=False,
    )

    currency = db.relationship("Currency")

    records = db.relationship(
        "Record",
        back_populates="account",
        passive_deletes=True,
    )


class Record(db.Model):
    __tablename__ = "records"

    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        nullable=False,
        index=True,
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

    account_id = db.Column(
        db.Integer,
        db.ForeignKey("accounts.id", ondelete="SET NULL"),
        nullable=True,
    )

    created_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    amount = db.Column(db.Numeric(18, 2), nullable=False)

    category = db.relationship(
        "Category",
        back_populates="records",
    )

    currency = db.relationship("Currency")

    account = db.relationship(
        "Account",
        back_populates="records",
    )

    __table_args__ = (
        db.CheckConstraint(
            "amount > 0 AND amount != 'NaN'::numeric",
            name="ck_record_amount_positive",
        ),
    )
    