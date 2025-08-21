from flask import Flask, render_template, redirect, url_for, request, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
import datetime

app = Flask(__name__)
app.config['SECRET_KEY'] = 'supersecretkey'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///expenses.db'
db = SQLAlchemy(app)

login_manager = LoginManager() #login manager instance
login_manager.login_view = 'login' 
login_manager.init_app(app) #attach login manager to flask app

# MODELS 

# 1. user model
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    expenses = db.relationship('Expense', backref='user', lazy=True)

# 2. expense model
class Expense(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)

# LOGIN MANAGER 
@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id)) #query DB for the User with that id and return it (or None)

# ROUTES
@app.route('/')
@login_required # decorator ensuring only logged-in users can access this view
def index():
    expenses = Expense.query.filter_by(user_id=current_user.id).all()
    total = sum([e.amount for e in expenses])
    return render_template('index.html', expenses=expenses, total=total)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = User.query.filter_by(username=request.form['username']).first()
        if user and check_password_hash(user.password, request.form['password']):
            login_user(user)
            return redirect(url_for('index'))
        flash("Invalid credentials")
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        hashed_pw = generate_password_hash(request.form['password'], method='pbkdf2:sha256')
        new_user = User(username=request.form['username'], password=hashed_pw)
        db.session.add(new_user)
        db.session.commit()
        flash("Account created! Please login.")
        return redirect(url_for('login'))
    return render_template('register.html')

# add expenses
@app.route('/add', methods=['POST'])
@login_required
def add_expense():
    title = request.form.get('title', '').strip()
    amount = request.form.get('amount', '').strip()

    if not title or not amount:
        flash(" Title and Amount are required!", "error")
        return redirect(url_for('index'))

    try:
        amount = float(amount)
    except ValueError:
        flash(" Amount must be a valid number!", "error")
        return redirect(url_for('index'))

    # link expense to current_user
    new_expense = Expense(title=title, amount=amount, user_id=current_user.id)
    db.session.add(new_expense)
    db.session.commit()

    # flash("Expense added successfully!", "success")
    return redirect(url_for('index'))


# edit expense
@app.route('/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_expense(id):
    expense = Expense.query.get_or_404(id)

    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        amount = request.form.get('amount', '').strip()

        if not title or not amount:
            flash(" Title and Amount are required!", "error")
            return redirect(url_for('edit_expense', id=id))

        try:
            expense.amount = float(amount)
        except ValueError:
            flash(" Amount must be a valid number!", "error")
            return redirect(url_for('edit_expense', id=id))

        expense.title = title
        db.session.commit()
        flash("Expense updated successfully!", "success")
        return redirect(url_for('index'))

    return render_template('edit.html', expense=expense)

@app.route('/delete/<int:id>')
@login_required
def delete_expense(id):
    expense = Expense.query.get_or_404(id)
    if expense.user_id == current_user.id:
        db.session.delete(expense)
        db.session.commit()
    return redirect(url_for('index'))

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
