from extensions import db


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
        nullable=False,
    )

    __table_args__ = (
        db.CheckConstraint(
            "role IN ('user', 'auditor', 'admin')",
            name="ck_user_role_valid",
        ),
    )
    