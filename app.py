from flask import Flask, render_template, redirect, url_for, request, flash
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config['SECRET_KEY'] = 'supersecretkey'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///expenses.db'
db = SQLAlchemy(app)  # connect Flask app with DB

# MODELS

class Expense(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    amount = db.Column(db.Float, nullable=False)

# ROUTES
@app.route('/')
def index():
    expenses = Expense.query.all()
    total = sum([e.amount for e in expenses])
    return render_template('index.html', expenses=expenses, total=total)

@app.route('/add', methods=['POST'])
def add_expense():
    title = request.form.get('title', '').strip()
    amount = request.form.get('amount', '').strip()

    if not title or not amount:
        flash("Title and Amount are required!", "error")
        return redirect(url_for('index'))

    try:
        amount = float(amount)
    except ValueError:
        flash("Amount must be a valid number!", "error")
        return redirect(url_for('index'))

    new_expense = Expense(title=title, amount=amount)
    db.session.add(new_expense)
    db.session.commit()
    return redirect(url_for('index'))

@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit_expense(id):
    expense = Expense.query.get_or_404(id)

    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        amount = request.form.get('amount', '').strip()

        if not title or not amount:
            flash("Title and Amount are required!", "error")
            return redirect(url_for('edit_expense', id=id))

        try:
            expense.amount = float(amount)
        except ValueError:
            flash("Amount must be a valid number!", "error")
            return redirect(url_for('edit_expense', id=id))

        expense.title = title
        db.session.commit()
        flash("Expense updated successfully!", "success")
        return redirect(url_for('index'))

    return render_template('edit.html', expense=expense)

@app.route('/delete/<int:id>')
def delete_expense(id):
    expense = Expense.query.get_or_404(id)
    db.session.delete(expense)
    db.session.commit()
    return redirect(url_for('index'))

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
