from flask import Flask, render_template, request, redirect, flash, url_for
from flask_sqlalchemy import SQLAlchemy
from flask_mail import Mail, Message
import os

app = Flask(__name__)
app.secret_key = "supersecreto123"

# --- Configuración base de datos ---
basedir = os.path.abspath(os.path.dirname(__file__))
db_path = os.path.join(basedir, "contactos.db")
app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{db_path}"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# --- Configuración correo ---
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = "71280853@continental.edu.pe"  # tu correo
app.config['MAIL_PASSWORD'] = "ijyc rjsa fuag wksb"          # clave de aplicación
app.config['MAIL_DEFAULT_SENDER'] = "71280853@continental.edu.pe"
mail = Mail(app)

# --- Modelos ---
class Contacto(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    telefono = db.Column(db.String(20))
    mensaje = db.Column(db.Text, nullable=False)

class Pedido(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    producto = db.Column(db.String(200), nullable=False)
    nombre = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    telefono = db.Column(db.String(20))
    mensaje = db.Column(db.Text)

# --- Crear tablas automáticamente ---
with app.app_context():
    db.create_all()

# --- Rutas principales ---
@app.route("/")
def index():
    return render_template("index.html")

@app.route("/productos")
def productos():
    return render_template("productos.html")

@app.route("/servicios")
def servicios():
    return render_template("servicios.html")

# --- Contacto ---
@app.route("/contacto", methods=["GET", "POST"])
def contacto():
    if request.method == "POST":
        nombre = request.form.get("nombre", "").strip()
        email = request.form.get("email", "").strip()
        telefono = request.form.get("telefono", "").strip()
        mensaje = request.form.get("mensaje", "").strip()

        if not nombre or not email or not mensaje:
            flash("⚠️ Por favor completa los campos obligatorios.", "warning")
            return redirect("/contacto")

        nuevo_contacto = Contacto(nombre=nombre, email=email, telefono=telefono, mensaje=mensaje)
        try:
            db.session.add(nuevo_contacto)
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            flash("⚠️ Error al guardar en la base de datos.", "danger")
            print(e)
            return redirect("/contacto")

        # Enviar correo
        try:
            msg = Message("Nuevo mensaje de contacto", recipients=["71280853@continental.edu.pe"])
            msg.body = f"""
Nuevo mensaje recibido desde la web:

Nombre: {nombre}
Correo: {email}
Teléfono: {telefono}
Mensaje:
{mensaje}
"""
            mail.send(msg)
            flash("✅ Tu mensaje ha sido enviado correctamente.", "success")
        except Exception as e:
            flash("⚠️ El mensaje se guardó, pero no se pudo enviar el correo.", "warning")
            print(e)

        return redirect("/contacto")

    return render_template("contacto.html")

# --- Comprar / Reservar producto ---
@app.route("/realizar_compra", methods=["POST"])
def realizar_compra():
    producto = request.form.get("producto")
    nombre = request.form.get("nombre")
    email = request.form.get("email")
    telefono = request.form.get("telefono")
    mensaje = request.form.get("mensaje")

    if not producto or not nombre or not email:
        flash("⚠️ Completa todos los campos obligatorios.", "warning")
        return redirect(url_for("productos"))

    pedido = Pedido(producto=producto, nombre=nombre, email=email, telefono=telefono, mensaje=mensaje)
    try:
        db.session.add(pedido)
        db.session.commit()
        flash(f"✅ Tu pedido de {producto} se ha registrado correctamente.", "success")
    except Exception as e:
        db.session.rollback()
        flash("⚠️ Error al registrar el pedido.", "danger")
        print("Error al guardar pedido:", e)

    # --- Enviar correo HTML al admin ---
    try:
        msg = Message(
            subject=f"Nuevo pedido: {producto}",
            recipients=["71280853@continental.edu.pe"],  # correo del admin
            html=f"""
            <html>
            <body style="font-family: Arial, sans-serif; background-color: #f9f9f9; padding: 20px;">
                <div style="max-width: 600px; margin: auto; background: #ffffff; padding: 20px; border-radius: 10px; box-shadow: 0 0 10px rgba(0,0,0,0.1);">
                    <h2 style="color: #333;">📦 Nuevo pedido registrado</h2>
                    <p>Se ha realizado un pedido desde la página web. Aquí están los detalles:</p>
                    <table style="width: 100%; border-collapse: collapse; margin-top: 15px;">
                        <tr>
                            <td style="padding: 8px; font-weight: bold;">Producto:</td>
                            <td style="padding: 8px;">{producto}</td>
                        </tr>
                        <tr style="background-color: #f2f2f2;">
                            <td style="padding: 8px; font-weight: bold;">Nombre del cliente:</td>
                            <td style="padding: 8px;">{nombre}</td>
                        </tr>
                        <tr>
                            <td style="padding: 8px; font-weight: bold;">Correo electrónico:</td>
                            <td style="padding: 8px;">{email}</td>
                        </tr>
                        <tr style="background-color: #f2f2f2;">
                            <td style="padding: 8px; font-weight: bold;">Teléfono:</td>
                            <td style="padding: 8px;">{telefono if telefono else 'Ninguno'}</td>
                        </tr>
                        <tr>
                            <td style="padding: 8px; font-weight: bold;">Mensaje adicional:</td>
                            <td style="padding: 8px;">{mensaje if mensaje else 'Ninguno'}</td>
                        </tr>
                    </table>
                    <p style="margin-top: 20px; color: #555;">Gracias por usar nuestro sistema de pedidos.</p>
                    <p style="text-align: center; margin-top: 30px;">
                        <a href="http://localhost:5000/admin/pedidos" style="display: inline-block; background-color: #007bff; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px;">Ver pedidos en la web</a>
                    </p>
                </div>
            </body>
            </html>
            """
        )
        mail.send(msg)
        flash("📧 El pedido también ha sido enviado por correo al administrador.", "info")
    except Exception as e:
        flash("⚠️ Pedido guardado, pero no se pudo enviar el correo.", "warning")
        print("Error al enviar correo del pedido:", e)

    return redirect(url_for("productos"))

    producto = request.form.get("producto")
    nombre = request.form.get("nombre")
    email = request.form.get("email")
    telefono = request.form.get("telefono")
    mensaje = request.form.get("mensaje")

    if not producto or not nombre or not email:
        flash("⚠️ Completa todos los campos obligatorios.", "warning")
        return redirect(url_for("productos"))

    pedido = Pedido(producto=producto, nombre=nombre, email=email, telefono=telefono, mensaje=mensaje)
    try:
        db.session.add(pedido)
        db.session.commit()
        flash(f"✅ Tu pedido de {producto} se ha registrado correctamente.", "success")
    except Exception as e:
        db.session.rollback()
        flash("⚠️ Error al registrar el pedido.", "danger")
        print("Error al guardar pedido:", e)

    # Enviar correo al admin
    try:
        msg = Message(f"Nuevo pedido: {producto}", recipients=["71280853@continental.edu.pe"])
        msg.body = f"""
Nuevo pedido registrado:

Producto: {producto}
Nombre: {nombre}
Correo: {email}
Teléfono: {telefono}
Mensaje: {mensaje}
"""
        mail.send(msg)
    except Exception as e:
        flash("⚠️ Pedido guardado, pero no se pudo enviar el correo.", "warning")
        print(e)

    return redirect(url_for("productos"))

# --- Rutas de administración ---
@app.route("/admin/contactos")
def ver_contactos():
    contactos = Contacto.query.order_by(Contacto.id.desc()).all()
    return render_template("ver_contactos.html", contactos=contactos)

@app.route("/admin/pedidos")
def ver_pedidos():
    pedidos = Pedido.query.order_by(Pedido.id.desc()).all()
    return render_template("ver_pedidos.html", pedidos=pedidos)

# --- Ejecutar app ---
if __name__ == "__main__":
    app.run(debug=True)
