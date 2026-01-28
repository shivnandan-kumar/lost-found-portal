from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(100), nullable=False)

class Item(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=False)
    location = db.Column(db.String(150))
    item_type = db.Column(db.String(10))  # lost / found
    status = db.Column(db.String(20), default="Open")  # Open / Matched
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"))
    user = db.relationship("User", backref="items")
    match_seen = db.Column(db.Boolean, default=False)
    finder_name = db.Column(db.String(100))
    finder_email = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=db.func.now())