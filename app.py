
from flask import Flask, render_template, request, redirect, url_for, session, flash
import mysql.connector
from mysql.connector import Error
from functools import wraps
import os

app = Flask(__name__)
app.secret_key = os.environ.get('FLASK_SECRET', 'change_this_secret')

DB_CONFIG = {
    'host': os.environ.get('DB_HOST', 'localhost'),
    'user': os.environ.get('DB_USER', 'root'),
    'password': os.environ.get('DB_PASS', ''),
    'database': os.environ.get('DB_NAME', 'unified_app_db')
}

def get_db_connection():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        return conn
    except Error as e:
        print('DB connection error:', e)
        return None

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login', next=request.url))
        return f(*args, **kwargs)
    return decorated_function

@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('crud'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        conn = get_db_connection()
        if conn:
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT id, username, password FROM usuarios WHERE username = %s LIMIT 1", (username,))
            user = cursor.fetchone()
            cursor.close()
            conn.close()
            if user and user['password'] == password:
                session['user_id'] = user['id']
                session['username'] = user['username']
                flash('Has iniciado sesión exitosamente.', 'success')
                return redirect(url_for('crud'))
            else:
                flash('Usuario o contraseña incorrectos.', 'danger')
        else:
            flash('No se pudo conectar a la base de datos.', 'danger')
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        confirm = request.form.get('confirm')
        if not username or not password or not confirm:
            flash('Por favor completa todos los campos.', 'warning')
            return redirect(url_for('register'))
        if password != confirm:
            flash('Las contraseñas no coinciden.', 'danger')
            return redirect(url_for('register'))
        conn = get_db_connection()
        if conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id FROM usuarios WHERE username=%s", (username,))
            exists = cursor.fetchone()
            if exists:
                flash('Ese usuario ya existe.', 'warning')
            else:
                cursor.execute("INSERT INTO usuarios (username, password) VALUES (%s, %s)", (username, password))
                conn.commit()
                flash('Usuario registrado correctamente. Ahora inicia sesión.', 'success')
            cursor.close()
            conn.close()
        else:
            flash('Error al conectar con la base de datos.', 'danger')
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Has cerrado sesión.', 'info')
    return redirect(url_for('login'))

@app.route('/crud')
@login_required
def crud():
    conn = get_db_connection()
    items = []
    if conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM items ORDER BY id DESC")
        items = cursor.fetchall()
        cursor.close()
        conn.close()
    return render_template('crud.html', items=items)


@app.route('/crud_demo')
def crud_demo():
    """Ruta de demostración que muestra la plantilla CRUD con datos de ejemplo
    sin requerir login. Útil para ver la UI rápidamente.
    """
    sample_items = [
        {'id': 101, 'title': 'Ejemplo: Comprar leche', 'description': 'Ir al supermercado y comprar leche entera.'},
        {'id': 102, 'title': 'Ejemplo: Llamar a Ana', 'description': 'Conversar sobre el proyecto y próximos pasos.'},
        {'id': 103, 'title': 'Ejemplo: Terminar informe', 'description': 'Completar el informe mensual y enviarlo por email.'},
    ]
    return render_template('crud.html', items=sample_items)

@app.route('/create', methods=['POST'])
@login_required
def create():
    title = request.form.get('title')
    description = request.form.get('description')
    conn = get_db_connection()
    if conn:
        cursor = conn.cursor()
        cursor.execute("INSERT INTO items (title, description) VALUES (%s, %s)", (title, description))
        conn.commit()
        cursor.close()
        conn.close()
        flash('Item creado.', 'success')
    else:
        flash('Error al conectar con la base de datos.', 'danger')
    return redirect(url_for('crud'))

@app.route('/edit/<int:item_id>', methods=['GET', 'POST'])
@login_required
def edit(item_id):
    conn = get_db_connection()
    if request.method == 'POST':
        title = request.form.get('title')
        description = request.form.get('description')
        if conn:
            cursor = conn.cursor()
            cursor.execute("UPDATE items SET title=%s, description=%s WHERE id=%s", (title, description, item_id))
            conn.commit()
            cursor.close()
            conn.close()
            flash('Item actualizado.', 'success')
        else:
            flash('Error al conectar con la base de datos.', 'danger')
        return redirect(url_for('crud'))
    else:
        item = None
        if conn:
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT * FROM items WHERE id=%s", (item_id,))
            item = cursor.fetchone()
            cursor.close()
            conn.close()
        return render_template('edit.html', item=item)

@app.route('/delete/<int:item_id>', methods=['POST'])
@login_required
def delete(item_id):
    conn = get_db_connection()
    if conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM items WHERE id=%s", (item_id,))
        conn.commit()
        cursor.close()
        conn.close()
        flash('Item eliminado.', 'warning')
    else:
        flash('Error al conectar con la base de datos.', 'danger')
    return redirect(url_for('crud'))

if __name__ == '__main__':
    app.run(debug=True)
