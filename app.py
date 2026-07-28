import os

from flask import Flask, render_template, request, redirect, url_for, flash
from flask_login import LoginManager, login_user, login_required
from flask_login import logout_user, current_user

from flask_mail import Mail, Message

from werkzeug.utils import secure_filename

from config import Config
from models import db, User, Event, Profile

app = Flask(__name__)

app.config.from_object(Config)

db.init_app(app)

mail = Mail(app)

login_manager = LoginManager()
login_manager.login_view = "login"
login_manager.init_app(app)


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


if not os.path.exists(app.config["UPLOAD_FOLDER"]):
    os.makedirs(app.config["UPLOAD_FOLDER"])


with app.app_context():
    db.create_all()
    print(app.config["UPLOAD_FOLDER"])

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form["name"]
        email = request.form["email"]
        password = request.form["password"]

        user = User.query.filter_by(email=email).first()

        if user:
            flash("Email already exists", "danger")
            return redirect(url_for("register"))

        new_user = User(
            name=name,
            email=email
        )

        new_user.set_password(password)

        db.session.add(new_user)
        db.session.commit()

        flash("Registration Successful", "success")

        return redirect(url_for("login"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form["email"].strip()
        password = request.form["password"]

        print("Email:", email)

        user = User.query.filter_by(email=email).first()

        print("User:", user)

        if user:
            print("Password Check:", user.check_password(password))

        if user and user.check_password(password):

            login_user(user)

            print("Logged In Successfully")

            flash("Login Successful", "success")

            return redirect(url_for("dashboard"))

        flash("Invalid Email or Password", "danger")

    return render_template("login.html")

@app.route("/logout")
@login_required
def logout():

    logout_user()

    flash("Logged Out Successfully", "info")

    return redirect(url_for("login"))

@app.route("/dashboard")
@login_required
def dashboard():

    total_events = Event.query.filter_by(
        user_id=current_user.id
    ).count()

    upcoming = Event.query.filter_by(
        user_id=current_user.id,
        status="Upcoming"
    ).count()

    ongoing = Event.query.filter_by(
        user_id=current_user.id,
        status="Ongoing"
    ).count()

    completed = Event.query.filter_by(
        user_id=current_user.id,
        status="Completed"
    ).count()

    cancelled = Event.query.filter_by(
        user_id=current_user.id,
        status="Cancelled"
    ).count()
    total_participants = len(current_user.joined_events)
    recent_events = Event.query.order_by(Event.id.desc()).all()

    return render_template(
    "dashboard.html",
    total_events=total_events,
    upcoming=upcoming,
    ongoing=ongoing,
    completed=completed,
    cancelled=cancelled,
    recent_events=recent_events,
    total_participants=total_participants
)

@app.route("/add_event", methods=["GET", "POST"])
@login_required
def add_event():

    if request.method == "POST":

        title = request.form["title"]
        category = request.form["category"]
        organizer = request.form["organizer"]
        venue = request.form["venue"]
        event_date = request.form["event_date"]
        event_time = request.form["event_time"]
        entry_fee = request.form["entry_fee"]
        max_participants = request.form["max_participants"]
        status = request.form["status"]
        description = request.form["description"]

        filename = ""

        banner = request.files["banner"]

        if banner and banner.filename != "":

            filename = secure_filename(banner.filename)

            banner.save(
                os.path.join(
                    app.config["UPLOAD_FOLDER"],
                    filename
                )
            )

        event = Event(

            title=title,
            category=category,
            organizer=organizer,
            venue=venue,
            event_date=event_date,
            event_time=event_time,
            entry_fee=float(entry_fee),
            max_participants=int(max_participants),
            status=status,
            banner=filename,
            description=description,
            user_id=current_user.id

        )

        db.session.add(event)
        db.session.commit()
        msg = Message(
            "Event Added Successfully",
             sender=app.config["MAIL_USERNAME"],
             recipients=[current_user.email]
        )

        msg.body = f"""
        Hello {current_user.name},

        Your event has been created successfully.

        Title : {title}
        Category : {category}
        Date : {event_date}
        Time : {event_time}
        Venue : {venue}
        Status : {status}

        Thank You
        """

        try:
            mail.send(msg)
        except Exception as e:
            print("Email Error:", e)

        flash("Event Added Successfully", "success")


        return redirect(url_for("events"))

    return render_template("add_event.html")





@app.route("/events")
@login_required
def events():

    page = request.args.get("page", 1, type=int)
    search = request.args.get("search", "")

    query = Event.query.filter_by(user_id=current_user.id)

    if search:
        query = query.filter(
            (Event.title.contains(search)) |
            (Event.category.contains(search)) |
            (Event.organizer.contains(search)) |
            (Event.status.contains(search))
        )

    pagination = query.paginate(page=page, per_page=5)

    return render_template(
        "events.html",
        pagination=pagination,
        search=search
    )


@app.route("/all_events")
@login_required
def all_events():

    events = Event.query.all()

    return render_template(
        "all_events.html",
        events=events
    )

@app.route("/join_event/<int:id>")
@login_required
def join_event(id):

    event = Event.query.get_or_404(id)

    # Event creator cannot join own event
    if event.user_id == current_user.id:
        flash("You cannot join your own event.", "warning")
        return redirect(url_for("dashboard"))

    # Already joined
    if current_user in event.participants:
        flash("You have already joined this event.", "warning")
        return redirect(url_for("dashboard"))

    # Event Full
    if len(event.participants) >= event.max_participants:
        flash("Event is Full.", "danger")
        return redirect(url_for("dashboard"))

    event.participants.append(current_user)

    db.session.commit()

    flash("Event Joined Successfully.", "success")

    return redirect(url_for("dashboard"))


@app.route("/participants/<int:id>")
@login_required
def participants(id):

    event = Event.query.get_or_404(id)

    return render_template(
        "participants.html",
        event=event
    )




@app.route("/edit_event/<int:id>", methods=["GET","POST"])
@login_required
def edit_event(id):

    event = Event.query.get_or_404(id)
    if event.user_id != current_user.id:

        flash("Unauthorized Access", "danger")

        return redirect(url_for("events"))

    if request.method == "POST":

        event.title = request.form["title"]
        event.category = request.form["category"]
        event.organizer = request.form["organizer"]
        event.venue = request.form["venue"]
        event.event_date = request.form["event_date"]
        event.event_time = request.form["event_time"]
        event.entry_fee = float(request.form["entry_fee"])
        event.max_participants = int(request.form["max_participants"])
        event.status = request.form["status"]
        event.description = request.form["description"]

        banner = request.files["banner"]

        if banner and banner.filename != "":

            filename = secure_filename(banner.filename)

            banner.save(
                os.path.join(
                    app.config["UPLOAD_FOLDER"],
                    filename
                )
            )

            event.banner = filename

        db.session.commit()

        flash("Event Updated Successfully","success")

        return redirect(url_for("events"))

    return render_template(
        "edit_event.html",
        event=event
    )

@app.route("/delete_event/<int:id>")
@login_required
def delete_event(id):

    event = Event.query.get_or_404(id)

    if event.user_id != current_user.id:

        flash("Unauthorized Access", "danger")

        return redirect(url_for("events"))

    if event.banner:

        image_path = os.path.join(
            app.config["UPLOAD_FOLDER"],
            event.banner
        )

        if os.path.exists(image_path):
            os.remove(image_path)

    db.session.delete(event)

    db.session.commit()

    flash("Event Deleted Successfully", "success")

    return redirect(url_for("events"))

@app.route("/search")
@login_required
def search():

    keyword = request.args.get("keyword")

    events = Event.query.filter(

        Event.user_id == current_user.id,

        Event.title.contains(keyword)

    ).all()

    return render_template(

        "events.html",

        pagination=None,

        events=events,

        search=keyword
    )


@app.route("/profile", methods=["GET", "POST"])
@login_required
def profile():

    profile = Profile.query.filter_by(
        user_id=current_user.id
    ).first()

    if request.method == "POST":

        phone = request.form["phone"]
        address = request.form["address"]
        gender = request.form["gender"]

        if profile:

            profile.phone = phone
            profile.address = address
            profile.gender = gender

        else:

            profile = Profile(
                phone=phone,
                address=address,
                gender=gender,
                user_id=current_user.id
            )

            db.session.add(profile)

        db.session.commit()

        flash("Profile Saved Successfully", "success")

        return redirect(url_for("profile"))

    return render_template(
        "profile.html",
        profile=profile
    )


@app.route("/event/<int:id>")
@login_required
def event_details(id):

    event = Event.query.get_or_404(id)

    return render_template(
        "event_details.html",
        event=event
    )

@app.errorhandler(404)
def page_not_found(error):

    return render_template("404.html"),404

if __name__ == "__main__":

    app.run(debug=True)