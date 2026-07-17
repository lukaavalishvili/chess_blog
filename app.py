from flask import Flask, render_template, redirect, url_for, flash, session

from flask_login import (
    LoginManager,
    login_user,
    logout_user,
    current_user
)

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

from models import db, User, Post

from forms import (
    LoginForm,
    RegisterForm,
    PostForm
)



app = Flask(__name__)


app.config["SECRET_KEY"] = "chess_secret_key"

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///chess.db"

app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False



db.init_app(app)



login_manager = LoginManager()

login_manager.init_app(app)

login_manager.login_view = "login"



@login_manager.user_loader
def load_user(user_id):

    return User.query.get(int(user_id))



@app.route("/")
def index():


    posts = Post.query.all()

    return render_template(
        "index.html",
        posts=posts
    )



@app.route("/posts", methods=["GET","POST"])
def posts():

    form = PostForm()


    if form.validate_on_submit():

        if not current_user.is_authenticated:

            return redirect(
                url_for("login")
            )


        post = Post(
            title=form.title.data,
            content=form.content.data,
            author=current_user.username
        )


        db.session.add(post)

        db.session.commit()


        flash(
            "Post added!",
            "success"
        )


        return redirect(
            url_for("posts")
        )



    posts = Post.query.all()


    return render_template(
        "posts.html",
        posts=posts,
        form=form
    )



@app.route("/login", methods=["GET","POST"])
def login():

    form = LoginForm()


    if form.validate_on_submit():

        user = User.query.filter_by(
            username=form.username.data
        ).first()


        if user and check_password_hash(
            user.password,
            form.password.data
        ):

            login_user(user)

            return redirect(
                url_for("index")
            )


        flash(
            "Wrong username or password",
            "danger"
        )


    return render_template(
        "login.html",
        form=form
    )

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))

@app.route("/register", methods=["GET", "POST"])
def register():

    form = RegisterForm()

    if form.validate_on_submit():

        existing_user = User.query.filter_by(
            username=form.username.data
        ).first()

        existing_email = User.query.filter_by(
            email=form.email.data
        ).first()


        if existing_user:

            flash(
                "Username already exists!",
                "danger"
            )

            return redirect(
                url_for("register")
            )


        if existing_email:

            flash(
                "Email already exists!",
                "danger"
            )

            return redirect(
                url_for("register")
            )


        hashed_password = generate_password_hash(
            form.password.data
        )


        new_user = User(

            username=form.username.data,

            email=form.email.data,

            password=hashed_password,

            is_admin=False

        )


        db.session.add(new_user)

        db.session.commit()


        flash(
            "Account created successfully!",
            "success"
        )


        return redirect(
            url_for("login")
        )


    return render_template(
        "register.html",
        form=form
    )
if __name__ == "__main__":

    with app.app_context():

        db.create_all()

    app.run(debug=True)

from flask import redirect, url_for, session

