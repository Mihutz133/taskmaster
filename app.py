from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from io import TextIOWrapper

import json
import csv



app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///tasks.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.String(500), default='')
    priority = db.Column(db.String(10), default='medium')
    completed = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

@app.route('/')
def index():
    
    filter_by = request.args.get('filter', 'all')
    if filter_by == 'active':
        tasks = Task.query.filter_by(completed=False).order_by(Task.created_at.desc()).all()
    elif filter_by == 'completed':
        tasks = Task.query.filter_by(completed=True).order_by(Task.created_at.desc()).all()
    else:
        tasks = Task.query.order_by(Task.created_at.desc()).all()

    total = Task.query.count()
    completed_count = Task.query.filter_by(completed=True).count()
    active_count = total - completed_count

    return render_template('index.html', tasks=tasks, filter_by=filter_by,
                           total=total, completed=completed_count, active=active_count)

@app.route('/add', methods=['POST'])
def add_task():

    file = request.files.get('file')

    title = request.form.get('title', '').strip()
    description = request.form.get('description', '').strip()
    priority = request.form.get('priority', 'medium')

    if (file and file.filename) or title:
        if file and file.filename.lower().endswith('.json'):
            import json, csv
            from io import TextIOWrapper

            if file.filename.endswith('.json'):
                data = json.load(file)

                for item in data:
                    task = Task(
                        title=item.get('title'),
                        description=item.get('description', ''),
                        priority=item.get('priority', 'medium')
                    )
                    db.session.add(task)

        elif file and file.filename.lower().endswith('.csv'):
            stream = TextIOWrapper(file, encoding='utf-8')
            reader = csv.DictReader(stream)
            for row in reader:
                task = Task(
                    title=row.get('title'),
                    description=row.get('description', ''),
                    priority=row.get('priority', 'medium')
                )
                db.session.add(task)
        else:
            task = Task(title=title, description=description, priority=priority)
            db.session.add(task)
        db.session.commit()
    return redirect(url_for('index'))

@app.route('/toggle/<int:task_id>', methods=['POST'])
def toggle_task(task_id):
    task = Task.query.get_or_404(task_id)
    task.completed = not task.completed
    db.session.commit()
    return redirect(url_for('index'))

@app.route('/delete/<int:task_id>', methods=['POST'])
def delete_task(task_id):
    task = Task.query.get_or_404(task_id)
    db.session.delete(task)
    db.session.commit()
    return redirect(url_for('index'))

@app.route('/edit/<int:task_id>', methods=['GET', 'POST'])
def edit_task(task_id):
    task = Task.query.get_or_404(task_id)
    if request.method == 'POST':
        task.title = request.form.get('title', task.title).strip()
        task.description = request.form.get('description', '').strip()
        task.priority = request.form.get('priority', task.priority)
        db.session.commit()
        return redirect(url_for('index'))
    return render_template('edit.html', task=task)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)




