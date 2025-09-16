from flask import Flask, request, jsonify, Response
from flask_sqlalchemy import SQLAlchemy
from dicttoxml import dicttoxml

# Configuración de Flask y SQLite
app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///tasks.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# Modelo de Tarea
class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.String(500))
    completed = db.Column(db.Boolean, default=False)

# Crear la base de datos
with app.app_context():
    db.create_all()

# Helper para serializar tareas
def task_to_dict(task):
    return {
        "id": task.id,
        "title": task.title,
        "description": task.description,
        "completed": task.completed
    }

# ===========================
# Endpoints
# ===========================

# GET /tasks -> Lista con filtros y búsqueda
@app.route('/tasks', methods=['GET'])
def get_tasks():
    completed = request.args.get('completed')
    search = request.args.get('search')

    query = Task.query

    if completed is not None:
        if completed.lower() == 'true':
            query = query.filter_by(completed=True)
        elif completed.lower() == 'false':
            query = query.filter_by(completed=False)

    if search:
        query = query.filter(
            (Task.title.ilike(f"%{search}%")) |
            (Task.description.ilike(f"%{search}%"))
        )

    tasks = query.all()
    return jsonify([task_to_dict(t) for t in tasks]), 200

# GET /tasks/xml -> Lista de tareas en XML
@app.route('/tasks/xml', methods=['GET'])
def get_tasks_xml():
    tasks = Task.query.all()
    tasks_list = [task_to_dict(t) for t in tasks]
    xml = dicttoxml(tasks_list, custom_root='tasks', attr_type=False)
    return Response(xml, mimetype='application/xml')

# POST /tasks -> Crear nueva tarea
@app.route('/tasks', methods=['POST'])
def create_task():
    data = request.get_json()
    if not data or not data.get('title'):
        return jsonify({"error": "'title' es obligatorio"}), 400

    new_task = Task(
        title=data['title'],
        description=data.get('description', ""),
        completed=data.get('completed', False)
    )
    db.session.add(new_task)
    db.session.commit()
    return jsonify(task_to_dict(new_task)), 201

# GET /tasks/<id> -> Obtener tarea específica
@app.route('/tasks/<int:task_id>', methods=['GET'])
def get_task(task_id):
    task = Task.query.get(task_id)
    if not task:
        return jsonify({"error": "Tarea no encontrada"}), 404
    return jsonify(task_to_dict(task)), 200

# PUT /tasks/<id> -> Actualizar tarea
@app.route('/tasks/<int:task_id>', methods=['PUT'])
def update_task(task_id):
    task = Task.query.get(task_id)
    if not task:
        return jsonify({"error": "Tarea no encontrada"}), 404

    data = request.get_json()
    if not data:
        return jsonify({"error": "JSON body requerido"}), 400

    task.title = data.get('title', task.title)
    task.description = data.get('description', task.description)
    task.completed = data.get('completed', task.completed)

    db.session.commit()
    return jsonify(task_to_dict(task)), 200

# DELETE /tasks/<id> -> Eliminar tarea
@app.route('/tasks/<int:task_id>', methods=['DELETE'])
def delete_task(task_id):
    task = Task.query.get(task_id)
    if not task:
        return jsonify({"error": "Tarea no encontrada"}), 404

    db.session.delete(task)
    db.session.commit()
    return '', 200

# Ejecutar la app
if __name__ == '__main__':
    app.run(debug=True, port=5000)
