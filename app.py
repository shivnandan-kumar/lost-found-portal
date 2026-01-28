from flask import Flask, render_template, request, redirect, url_for, session
from models import db, User, Item
from datetime import timedelta

app = Flask(__name__)

# ================= CONFIG =================
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///lostfound.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SECRET_KEY"] = "secret123"

db.init_app(app)

with app.app_context():
    db.create_all()

# ================= HOME =================
@app.route("/")
def home():
    if "user_id" not in session:
        return redirect(url_for("login"))
    return redirect(url_for("dashboard"))

# ================= REGISTER =================
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        password = request.form["password"]

        if User.query.filter_by(email=email).first():
            return "User already exists"

        user = User(name=name, email=email, password=password)
        db.session.add(user)
        db.session.commit()

        return redirect(url_for("login"))

    return render_template("register.html")

# ================= LOGIN =================
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        user = User.query.filter_by(email=email, password=password).first()

        if user:
            session["user_id"] = user.id
            return redirect(url_for("dashboard"))
        else:
            return "Email or password galat"

    return render_template("login.html")

# ================= LOGOUT =================
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

# ================= DASHBOARD =================
@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect(url_for("login"))

    user = User.query.get(session.get("user_id"))
    if not user:
        session.clear()
        return redirect(url_for("login"))

    lost_count = Item.query.filter_by(item_type="lost").count()
    found_count = Item.query.filter_by(item_type="found").count()

    from_date = request.args.get("from_date")
    to_date = request.args.get("to_date")
    search = request.args.get("search")

    query = Item.query

    if search:
        query = query.filter(Item.title.ilike(f"%{search}%"))

    if from_date:
        query = query.filter(Item.created_at >= from_date)

    if to_date:
        query = query.filter(Item.created_at <= to_date)

    recent_items = query.order_by(Item.created_at.desc()).all()

    for item in recent_items:
        item.local_time = item.created_at + timedelta(hours=5, minutes=30)

    # ---------- MATCH CHECK ----------
    match_found = False

    user_lost_items = Item.query.filter_by(
        user_id=user.id,
        item_type="lost"
    ).all()

    for lost in user_lost_items:
        found_match = Item.query.filter(
            Item.item_type == "found",
            Item.title.ilike(f"%{lost.title}%"),
            Item.match_seen == False
        ).first()

        if found_match:
            match_found = True
            break
    # ---------- END MATCH CHECK ----------

    return render_template(
        "dashboard.html",
        user=user,
        lost_count=lost_count,
        found_count=found_count,
        recent_items=recent_items,
        match_found=match_found
    )

# ================= MATCHES =================
@app.route("/matches")
def matches():
    if "user_id" not in session:
        return redirect(url_for("login"))

    user = User.query.get(session.get("user_id"))
    if not user:
        return redirect(url_for("login"))

    lost_items = Item.query.filter_by(
        user_id=user.id,
        item_type="lost"
    ).all()

    matched_items = []

    for lost in lost_items:
        found = Item.query.filter(
            Item.item_type == "found",
            Item.title.ilike(f"%{lost.title}%")
        ).first()

        if found:
            found.match_seen = True
            db.session.commit()
            matched_items.append(found)

    return render_template(
        "matches.html",
        matched_items=matched_items
    )

# ================= ADD ITEM =================
@app.route("/add_item/<item_type>", methods=["GET", "POST"])
def add_item(item_type):
    if "user_id" not in session:
        return redirect(url_for("login"))

    if item_type not in ["lost", "found"]:
        return "Invalid item type"

    if request.method == "POST":
        title = request.form["title"]
        location = request.form["location"]
        description = request.form["description"]

        item = Item(
            title=title,
            location=location,
            description=description,
            item_type=item_type,
            user_id=session["user_id"]
        )

        db.session.add(item)
        db.session.commit()

        return redirect(url_for("dashboard"))

    return render_template("add_item.html", item_type=item_type)

# ================= RUN =================
if __name__ == "__main__":
    app.run(debug=True)