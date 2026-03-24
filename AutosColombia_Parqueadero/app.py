from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
import mysql.connector

app = Flask(__name__)
app.secret_key = 'clave_secreta_autos_colombia' # Necesario para manejar sesiones

# CONFIGURACIÓN DE LA BASE DE DATOS

def conectar_bd():
    return mysql.connector.connect(
        host="localhost",
        user="root",          # Cambia esto por tu usuario de MySQL
        password="",          # Cambia esto por tu contraseña de MySQL
        database="autos_colombia_parqueadero"
    )


# CASO DE USO: INICIAR SESIÓN (US-01)

@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        conexion = conectar_bd()
        cursor = conexion.cursor(dictionary=True)
        cursor.execute("SELECT * FROM USUARIO WHERE username = %s", (username,))
        usuario = cursor.fetchone()
        cursor.close()
        conexion.close()

        # Validar si el usuario existe y verificar el Hash de la contraseña
        if usuario and check_password_hash(usuario['password_hash'], password):
            session['id_usuario'] = usuario['id_usuario']
            session['rol'] = usuario['rol']
            session['nombre'] = usuario['nombre_completo']
            return redirect(url_for('dashboard'))
        else:
            flash('Usuario o contraseña incorrectos.')
            
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

# ==========================================
# CASO DE USO: PANEL DE CELDAS / DASHBOARD (US-06)
# ==========================================
@app.route('/dashboard')
def dashboard():
    if 'id_usuario' not in session: return redirect(url_for('login'))
    
    conexion = conectar_bd()
    cursor = conexion.cursor(dictionary=True)
    cursor.execute("SELECT * FROM CELDA ORDER BY numero_celda ASC")
    celdas = cursor.fetchall()
    cursor.close()
    conexion.close()
    
    return render_template('dashboard.html', celdas=celdas, rol=session['rol'])

# ==========================================
# CASO DE USO: GESTIÓN DE USUARIOS (US-02, US-03, US-04)
# ==========================================
@app.route('/usuarios', methods=['GET', 'POST'])
def gestion_usuarios():
    # Solo el Administrador puede entrar aquí
    if 'id_usuario' not in session or session['rol'] != 'Administrador': 
        return redirect(url_for('dashboard'))
        
    conexion = conectar_bd()
    cursor = conexion.cursor(dictionary=True)
    
    if request.method == 'POST':
        # Crear un nuevo usuario
        nombre = request.form['nombre']
        username = request.form['username']
        rol = request.form['rol']
        password = request.form['password']
        
        # CIFRADO DE CONTRASEÑA (RNF-01 Seguridad)
        hash_pwd = generate_password_hash(password)
        
        try:
            cursor.execute("INSERT INTO USUARIO (nombre_completo, username, rol, password_hash) VALUES (%s, %s, %s, %s)", 
                           (nombre, username, rol, hash_pwd))
            conexion.commit()
            flash('Usuario creado exitosamente.')
        except:
            flash('Error: El nombre de usuario ya existe.')

    # Listar usuarios para mostrar en la tabla
    cursor.execute("SELECT id_usuario, nombre_completo, username, rol FROM USUARIO")
    usuarios = cursor.fetchall()
    cursor.close()
    conexion.close()
    
    return render_template('usuarios.html', usuarios=usuarios)

# ==========================================
# CASO DE USO: GESTIÓN DE CELDAS (US-05, US-07)
# ==========================================
@app.route('/celdas', methods=['GET', 'POST'])
def gestion_celdas():
    if 'id_usuario' not in session or session['rol'] != 'Administrador': 
        return redirect(url_for('dashboard'))

    conexion = conectar_bd()
    cursor = conexion.cursor(dictionary=True)

    if request.method == 'POST':
        numero_celda = request.form['numero_celda']
        piso = request.form['piso']
        tipo = request.form['tipo_permitido']
        
        try:
            cursor.execute("INSERT INTO CELDA (numero_celda, piso, tipo_permitido) VALUES (%s, %s, %s)", 
                           (numero_celda, piso, tipo))
            conexion.commit()
            flash('Celda agregada correctamente.')
        except:
            flash('Error: El número de celda ya existe.')

    cursor.execute("SELECT * FROM CELDA")
    celdas = cursor.fetchall()
    cursor.close()
    conexion.close()

    return render_template('celdas.html', celdas=celdas)

# Ejecutar la aplicación
if __name__ == '__main__':
    app.run(debug=True)