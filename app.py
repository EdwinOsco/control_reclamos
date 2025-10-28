from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3

app = Flask(__name__)
app.secret_key = 'claveSecreta'

def get_db_connection():
    conn = sqlite3.connect('bd_soporte.db')
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/')
def index():
    return redirect(url_for('reclamos'))

# ------------------ USUARIOS ------------------

@app.route('/usuarios')
def usuarios():
    conn = get_db_connection()
    usuarios = conn.execute('SELECT * FROM usuarios').fetchall()
    conn.close()
    return render_template('usuarios.html', usuarios=usuarios)

@app.route('/usuario/nuevo', methods=['GET', 'POST'])
def nuevo_usuario():
    if request.method == 'POST':
        nombre = request.form['nombre']
        correo = request.form['correo']
        tipo = request.form['tipo']
        conn = get_db_connection()
        try:
            conn.execute('INSERT INTO usuarios (nombre, correo, tipo) VALUES (?, ?, ?)', 
                         (nombre, correo, tipo))
            conn.commit()
            flash('Usuario creado exitosamente', 'success')
        finally:
            conn.close()
        return redirect(url_for('usuarios'))
    return render_template('form_usuario.html')

@app.route('/usuario/editar/<int:id>', methods=['GET', 'POST'])
def editar_usuario(id):
    conn = get_db_connection()
    usuario = conn.execute('SELECT * FROM usuarios WHERE id = ?', (id,)).fetchone()
    if request.method == 'POST':
        nombre = request.form['nombre']
        correo = request.form['correo']
        tipo = request.form['tipo']
        try:
            conn.execute('UPDATE usuarios SET nombre = ?, correo = ?, tipo = ? WHERE id = ?',
                         (nombre, correo, tipo, id))
            conn.commit()
            flash('Usuario actualizado', 'success')
        finally:
            conn.close()
        return redirect(url_for('usuarios'))
    conn.close()
    return render_template('form_usuario.html', usuario=usuario)

@app.route('/usuario/eliminar/<int:id>')
def eliminar_usuario(id):
    conn = get_db_connection()
    try:
        conn.execute('DELETE FROM usuarios WHERE id = ?', (id,))
        conn.commit()
        flash('Usuario eliminado', 'success')
    finally:
        conn.close()
    return redirect(url_for('usuarios'))

# ------------------ RECLAMOS ------------------

@app.route('/reclamos')
def reclamos():
    conn = get_db_connection()
    reclamos = conn.execute('''
        SELECT r.id, r.asunto, r.descripcion, r.fecha, r.estado,
               u.nombre || ' (' || u.tipo || ')' AS usuario
        FROM reclamos r
        JOIN usuarios u ON r.id_usuario = u.id
    ''').fetchall()
    conn.close()
    return render_template('reclamos.html', reclamos=reclamos)

@app.route('/reclamo/nuevo', methods=['GET', 'POST'])
def nuevo_reclamo():
    conn = get_db_connection()
    if request.method == 'POST':
        id_usuario = request.form['id_usuario']
        asunto = request.form['asunto']
        descripcion = request.form['descripcion']
        fecha = request.form['fecha']
        estado = 'pendiente'
        try:
            conn.execute('INSERT INTO reclamos (id_usuario, asunto, descripcion, fecha, estado) VALUES (?, ?, ?, ?, ?)',
                         (id_usuario, asunto, descripcion, fecha, estado))
            conn.commit()
            flash('Reclamo registrado exitosamente', 'success')
        finally:
            conn.close()
        return redirect(url_for('reclamos'))
    usuarios = conn.execute('SELECT id, nombre FROM usuarios').fetchall()
    conn.close()
    return render_template('form_reclamo.html', usuarios=usuarios)

@app.route('/reclamo/editar/<int:id>', methods=['GET', 'POST'])
def editar_reclamo(id):
    conn = get_db_connection()
    reclamo = conn.execute('SELECT * FROM reclamos WHERE id = ?', (id,)).fetchone()
    if request.method == 'POST':
        asunto = request.form['asunto']
        descripcion = request.form['descripcion']
        estado = request.form['estado']
        try:
            conn.execute('UPDATE reclamos SET asunto = ?, descripcion = ?, estado = ? WHERE id = ?',
                         (asunto, descripcion, estado, id))
            conn.commit()
            flash('Reclamo actualizado', 'success')
        finally:
            conn.close()
        return redirect(url_for('reclamos'))
    conn.close()
    return render_template('form_reclamo.html', reclamo=reclamo)

@app.route('/reclamo/eliminar/<int:id>')
def eliminar_reclamo(id):
    conn = get_db_connection()
    try:
        conn.execute('DELETE FROM reclamos WHERE id = ?', (id,))
        conn.commit()
        flash('Reclamo eliminado', 'success')
    finally:
        conn.close()
    return redirect(url_for('reclamos'))

# ------------------ RESPUESTAS ------------------

@app.route('/respuestas/<int:id_reclamo>')
def respuestas(id_reclamo):
    conn = get_db_connection()
    try:
        respuestas = conn.execute('SELECT * FROM respuestas WHERE id_reclamo = ?', (id_reclamo,)).fetchall()
        reclamo = conn.execute('SELECT id, asunto FROM reclamos WHERE id = ?', (id_reclamo,)).fetchone()
    finally:
        conn.close()
    return render_template('respuestas.html', respuestas=respuestas, reclamo=reclamo)

@app.route('/respuesta/nueva/<int:id_reclamo>', methods=['GET', 'POST'])
def nueva_respuesta(id_reclamo):
    if request.method == 'POST':
        contenido = request.form['contenido']
        fecha_respuesta = request.form['fecha_respuesta']
        conn = get_db_connection()
        try:
            conn.execute('INSERT INTO respuestas (id_reclamo, contenido, fecha_respuesta) VALUES (?, ?, ?)',
                         (id_reclamo, contenido, fecha_respuesta))
            conn.execute('UPDATE reclamos SET estado = ? WHERE id = ?', ('resuelto', id_reclamo))
            conn.commit()
            flash('Respuesta registrada y reclamo marcado como resuelto', 'success')
        finally:
            conn.close()
        return redirect(url_for('respuestas', id_reclamo=id_reclamo))
    return render_template('form_respuesta.html', id_reclamo=id_reclamo)

# ------------------ EJECUCIÓN ------------------

if __name__ == '__main__':
    app.run(debug=True, use_reloader=False)
