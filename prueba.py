from app import db, Task, app

with app.app_context():
    tasks = Task.query.all()
    for t in tasks:
        print(f"ID: {t.id}, Título: {t.title}, Descripción: {t.description}, Completada: {t.done}")
