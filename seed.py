from app import app
from models import db, User

with app.app_context():
    user = User(
        name="Test User",
        email="test@gmail.com",
        password="1234"
    )
    db.session.add(user)
    db.session.commit()
    print("User inserted successfully")