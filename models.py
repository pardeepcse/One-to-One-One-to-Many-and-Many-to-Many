from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()


# Many-to-Many Association Table

event_participants = db.Table(
    "event_participants",

    db.Column(
        "user_id",
        db.Integer,
        db.ForeignKey("user.id")
    ),

    db.Column(
        "event_id",
        db.Integer,
        db.ForeignKey("event.id")
    )
)



# User Model

class User(UserMixin, db.Model):

    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String(100), nullable=False)

    email = db.Column(db.String(120), unique=True, nullable=False)

    password = db.Column(db.String(255), nullable=False)

    # One-to-Many
    events = db.relationship("Event", backref="user", lazy=True)

    # One-to-One
    profile = db.relationship(
        "Profile",
        backref="user",
        uselist=False
    )

    # Many-to-Many
    joined_events = db.relationship(
        "Event",
        secondary=event_participants,
        back_populates="participants"
    )

    def set_password(self, password):
        self.password = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password, password)


# Profile Model


class Profile(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    phone = db.Column(db.String(20), nullable=False)

    address = db.Column(db.String(200), nullable=False)

    gender = db.Column(db.String(20), nullable=False)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("user.id"),
        unique=True,
        nullable=False
    )


#  Event Model


class Event(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    title = db.Column(db.String(200), nullable=False)

    category = db.Column(db.String(100), nullable=False)

    organizer = db.Column(db.String(150), nullable=False)

    event_date = db.Column(db.String(20), nullable=False)

    event_time = db.Column(db.String(20), nullable=False)

    venue = db.Column(db.String(200), nullable=False)

    entry_fee = db.Column(db.Float, nullable=False)

    max_participants = db.Column(db.Integer, nullable=False)

    status = db.Column(db.String(50), nullable=False)

    banner = db.Column(db.String(200))

    description = db.Column(db.Text, nullable=False)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("user.id"),
        nullable=False
    )

    participants = db.relationship(
        "User",
        secondary=event_participants,
        back_populates="joined_events"
    )