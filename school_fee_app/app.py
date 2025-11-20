from flask import Flask, render_template, request, redirect, session, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import (
    LoginManager, UserMixin, login_user, login_required,
    current_user, logout_user
)
from werkzeug.security import generate_password_hash, check_password_hash
import stripe
from functools import wraps


# --------------------- BASIC APP CONFIG --------------------------

app = Flask(__name__)
app.config['SECRET_KEY'] = 'mysecretkey'

# MySQL Database Connection
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:umangsql12@localhost/school_fee_db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Login Manager
login_manager = LoginManager(app)
login_manager.login_view = "login"

@app.route('/')
def index():
    return render_template('index.html')

# Stripe Keys (replace with your keys)
app.config['STRIPE_SECRET_KEY'] = "pk_test_51SVGFbD0qvbXKfNTK1TDlxQHQY16qhDZQB3YAuVimI1rTSMtSAKxjEiS2Zk72z9bIJvU6jdrCgHmyDUKu4YNxXvg00KbnptCBw"
app.config['STRIPE_PUBLISHABLE_KEY'] = "sk_test_51SVGFbD0qvbXKfNT8EG2NBKcaxb98YPylviAKjJpupBkgMYyAEOvZtMmqEw6Mkg2YicxGcGpW1OHMdoh3zhuYt4n00jVjKEmTH"

stripe.api_key = app.config['STRIPE_SECRET_KEY']

# --------------------- MODELS --------------------------

class Student(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50))
    class_name = db.Column(db.String(10))
    roll_no = db.Column(db.String(20))
    parent_phone = db.Column(db.String(15))
    email = db.Column(db.String(50), unique=True)
    password = db.Column(db.String(200))  # hashed password


class FeeTransaction(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer)
    amount = db.Column(db.Float)
    stripe_session_id = db.Column(db.String(120))
    status = db.Column(db.String(20), default="pending")


class Admin(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True)
    password = db.Column(db.String(200))


@login_manager.user_loader
def load_user(user_id):
    return Student.query.get(int(user_id))


# --------------------- SIGNUP --------------------------

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == "POST":
        name = request.form['name']
        class_name = request.form['class_name']
        roll_no = request.form['roll_no']
        phone = request.form['phone']
        email = request.form['email']
        password = request.form['password']

        hashed_pw = generate_password_hash(password)

        user = Student(
            name=name,
            class_name=class_name,
            roll_no=roll_no,
            parent_phone=phone,
            email=email,
            password=hashed_pw
        )

        db.session.add(user)
        db.session.commit()
        flash("Account created successfully!", "success")
        return redirect(url_for('login'))

    return render_template('signup.html')


# --------------------- LOGIN --------------------------

@app.route('/admin-login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        admin = Admin.query.filter_by(username=username, password=password).first()

        if admin:
            session['admin'] = True
            return redirect(url_for('admin_dashboard'))
        else:
            flash("Invalid admin credentials", "danger")

    return render_template('admin_login.html')
def admin_required(f):
    @wraps(f)
    def secure_function(*args, **kwargs):
        if not session.get('admin'):
            return redirect(url_for('admin_login'))
        return f(*args, **kwargs)
    return secure_function

@app.route('/admin-dashboard')
@admin_required
def admin_dashboard():

    all_students = Student.query.all()
    fee_txns = FeeTransaction.query.order_by(FeeTransaction.id.desc()).all()
    total_collected = sum(t.amount for t in fee_txns if t.status == 'paid')

    return render_template(
        'admin_dashboard.html',
        students=all_students,
        txns=fee_txns,
        total_collected=total_collected
    )



@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == "POST":
        email = request.form['email']
        password = request.form['password']

        user = Student.query.filter_by(email=email).first()

        if user and check_password_hash(user.password, password):
            login_user(user)
            return redirect(url_for('dashboard'))
        else:
            flash("Invalid credentials", "danger")

    return render_template('login.html')

@app.route('/dashboard')
@login_required
def dashboard():
    student = Student.query.get(current_user.id)
    return render_template('dashboard.html', student=student)

# --------------------- LOGOUT --------------------------

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))


# --------------------- PROFILE PAGE --------------------------

@app.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    student = Student.query.get(current_user.id)

    if request.method == "POST":
        student.name = request.form['name']
        student.class_name = request.form['class_name']
        student.roll_no = request.form['roll_no']
        student.parent_phone = request.form['parent_phone']

        db.session.commit()
        flash("Profile updated!", "success")
        return redirect(url_for('profile'))

    return render_template('profile.html', student=student)


# --------------------- PAY FEE --------------------------

@app.route('/pay', methods=['GET', 'POST'])
@login_required
def pay():
    if request.method == "POST":
        amount = float(request.form['amount'])

        # Create local transaction
        txn = FeeTransaction(student_id=current_user.id, amount=amount)
        db.session.add(txn)
        db.session.commit()

        # Stripe checkout session
        session = stripe.checkout.Session.create(
            payment_method_types=['card'],
            line_items=[{
                'price_data': {
                    'currency': 'inr',
                    'product_data': {
                        'name': f"School Fee Payment (Roll No: {current_user.roll_no})"
                    },
                    'unit_amount': int(amount * 100),
                },
                'quantity': 1,
            }],
            mode='payment',
            success_url=url_for('payment_success', _external=True) + "?session_id={CHECKOUT_SESSION_ID}",
            cancel_url=url_for('pay', _external=True),
            metadata={'transaction_id': txn.id}
        )

        txn.stripe_session_id = session.id
        db.session.commit()

        return redirect(session.url, code=303)

    return render_template('pay.html', stripe_key=app.config['STRIPE_PUBLISHABLE_KEY'])


# --------------------- PAYMENT SUCCESS --------------------------

@app.route('/payment_success')
@login_required
def payment_success():
    session_id = request.args.get('session_id')

    if not session_id:
        flash("Session ID missing", "danger")
        return redirect(url_for('profile'))

    session = stripe.checkout.Session.retrieve(session_id)

    txn = FeeTransaction.query.filter_by(stripe_session_id=session_id).first()
    if txn:
        txn.status = session.payment_status
        db.session.commit()

    return render_template('payment_success.html', session=session, txn=txn)


# --------------------- DB CREATOR COMMAND --------------------------

@app.cli.command("init-db")
def init_db():
    db.create_all()
    print("Database initialized!")


# --------------------- RUN THE APP --------------------------

if __name__ == "__main__":
    app.run(debug=True)
