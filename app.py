from collections import defaultdict
from flask import Flask, render_template, request, redirect, url_for, session, jsonify, flash, abort
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from datetime import datetime, timezone

from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from werkzeug.security import generate_password_hash, check_password_hash
from flask_wtf.csrf import CSRFProtect
from flask_wtf import FlaskForm
from wtforms import StringField, EmailField, TelField, TextAreaField, SelectField, IntegerField, SubmitField
from wtforms.validators import DataRequired, Email, Optional, NumberRange, Length
import re
from sqlalchemy import func, text
from functools import wraps
from sqlalchemy.orm import joinedload
import traceback
import os
from dotenv import load_dotenv
from urllib.parse import quote_plus

# Decorador de control de roles para las rutas de la aplicación
def roles_required(*roles):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated:
                flash('Debes iniciar sesión', 'danger')
                return redirect(url_for('login'))

            # Convertimos todo a minúsculas para evitar problemas de capitalización
            user_role = current_user.rol.lower() if current_user.rol else ""
            allowed_roles = [r.lower() for r in roles]
            if 'admin' in allowed_roles and 'administrador' not in allowed_roles:
                allowed_roles.append('administrador')
            elif 'administrador' in allowed_roles and 'admin' not in allowed_roles:
                allowed_roles.append('admin')

            if user_role in ("admin", "administrador"):
                return f(*args, **kwargs)

            if user_role not in allowed_roles:
                flash('No tienes permisos para acceder a esta página', 'danger')
                return redirect(url_for('login'))

            return f(*args, **kwargs)
        return decorated_function
    return decorator

app = Flask(__name__)

# Configuración de PostgreSQL 
load_dotenv()

db_user = os.getenv("DB_USER")
db_password = quote_plus(os.getenv("DB_PASSWORD", ""))
db_host = os.getenv("DB_HOST", "localhost")
db_port = os.getenv("DB_PORT", "5432")
db_name = os.getenv("DB_NAME", "taller_motos")

database_url = os.getenv("DATABASE_URL", "").strip()
if database_url.startswith("postgres://"):
    database_url = database_url.replace("postgres://", "postgresql://", 1)

if database_url:
    app.config["SQLALCHEMY_DATABASE_URI"] = database_url
else:
    app.config["SQLALCHEMY_DATABASE_URI"] = (
        f"postgresql://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}"
    )

app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY") or "dev-secret-change-in-prod"

is_https = (
    os.getenv("HTTPS_ENABLED", "").strip().lower() in ("1", "true", "yes")
    or os.getenv("FLASK_ENV", "").strip().lower() == "production"
)
if is_https:
    app.config["SESSION_COOKIE_SECURE"] = True
    app.config["SESSION_COOKIE_HTTPONLY"] = True
    app.config["SESSION_COOKIE_SAMESITE"] = "Lax"


# ==========================================
# RECOMENDACIÓN DE MANTENIMIENTO
# ==========================================

def obtener_recomendacion_mantenimiento(motocicleta):

    kilometraje_actual = motocicleta.kilometraje_actual or 0

    ultimo_mantenimiento = (
        motocicleta.kilometraje_ultimo_mantenimiento or 0
    )

    kilometros_recorridos = (
        kilometraje_actual - ultimo_mantenimiento
    )

    intervalo_mantenimiento = 3000

    kilometros_restantes = (
        intervalo_mantenimiento - kilometros_recorridos
    )

    if kilometros_recorridos < 0:
        return {
            'estado': 'error',
            'mensaje': (
                'El kilometraje actual no puede ser menor '
                'que el del último mantenimiento.'
            ),
            'kilometros_recorridos': kilometros_recorridos,
            'kilometros_restantes': 0
        }

    if kilometros_recorridos >= intervalo_mantenimiento:

        kilometros_excedidos = (
            kilometros_recorridos - intervalo_mantenimiento
        )

        return {
            'estado': 'vencido',
            'mensaje': (
                f'Mantenimiento vencido. '
                f'Se ha excedido en aproximadamente '
                f'{kilometros_excedidos} km.'
            ),
            'kilometros_recorridos': kilometros_recorridos,
            'kilometros_restantes': 0,
            'kilometros_excedidos': kilometros_excedidos
        }

    if kilometros_restantes <= 500:
        return {
            'estado': 'proximo',
            'mensaje': (
                f'Mantenimiento próximo. '
                f'Faltan aproximadamente '
                f'{kilometros_restantes} km.'
            ),
            'kilometros_recorridos': kilometros_recorridos,
            'kilometros_restantes': kilometros_restantes,
            'kilometros_excedidos': 0
        }

    return {
        'estado': 'normal',
        'mensaje': (
            f'Mantenimiento al dí­a. '
            f'Faltan aproximadamente '
            f'{kilometros_restantes} km.'
        ),
        'kilometros_recorridos': kilometros_recorridos,
        'kilometros_restantes': kilometros_restantes,
        'kilometros_excedidos': 0
    }


# ==========================================
# RECOMENDACIONES DE SERVICIO
# ==========================================

def obtener_recomendaciones_servicio(motocicleta):

    kilometraje_actual = motocicleta.kilometraje_actual or 0

    ultimo_mantenimiento = (
        motocicleta.kilometraje_ultimo_mantenimiento or 0
    )

    kilometros_recorridos = (
        kilometraje_actual - ultimo_mantenimiento
    )

    recomendaciones = []

    if kilometros_recorridos >= 3000:

        recomendaciones = [
            'Cambio y revisión del aceite del motor',
            'Revisión del sistema de frenos',
            'Revisión y lubricación de cadena',
            'Revisión de transmisión',
            'Revisión del estado de las llantas',
            'Revisión del sistema eléctrico'
        ]

    elif kilometros_recorridos >= 2500:

        recomendaciones = [
            'Revisar nivel y estado del aceite',
            'Revisar sistema de frenos',
            'Revisar y lubricar cadena',
            'Revisar presión y estado de las llantas'
        ]

    elif kilometros_recorridos >= 1500:

        recomendaciones = [
            'Verificar nivel de aceite',
            'Revisar presión de las llantas',
            'Inspección visual de frenos',
            'Revisar tensión de la cadena'
        ]

    else:

        recomendaciones = [
            'Mantener seguimiento del kilometraje',
            'Realizar inspecciones preventivas periódicas'
        ]

    return recomendaciones

def obtener_recomendacion_mantenimiento(motocicleta):

    kilometraje_actual = motocicleta.kilometraje_actual or 0

    ultimo_mantenimiento = (
        motocicleta.kilometraje_ultimo_mantenimiento or 0
    )

    kilometros_recorridos = (
        kilometraje_actual - ultimo_mantenimiento
    )

    intervalo_mantenimiento = 3000

    kilometros_restantes = (
        intervalo_mantenimiento - kilometros_recorridos
    )

    if kilometros_recorridos < 0:
        return {
            'estado': 'error',
            'mensaje': (
                'El kilometraje actual no puede ser menor '
                'que el del último mantenimiento.'
            ),
            'kilometros_recorridos': kilometros_recorridos,
            'kilometros_restantes': 0,
            'kilometros_excedidos': 0
        }

    if kilometros_recorridos >= intervalo_mantenimiento:

        kilometros_excedidos = (
            kilometros_recorridos - intervalo_mantenimiento
        )

        return {
            'estado': 'vencido',
            'mensaje': (
                f'Mantenimiento vencido. '
                f'Se ha excedido en aproximadamente '
                f'{kilometros_excedidos} km.'
            ),
            'kilometros_recorridos': kilometros_recorridos,
            'kilometros_restantes': 0,
            'kilometros_excedidos': kilometros_excedidos
        }

    if kilometros_restantes <= 500:
        return {
            'estado': 'proximo',
            'mensaje': (
                f'Mantenimiento próximo. '
                f'Faltan aproximadamente '
                f'{kilometros_restantes} km.'
            ),
            'kilometros_recorridos': kilometros_recorridos,
            'kilometros_restantes': kilometros_restantes,
            'kilometros_excedidos': 0
        }

    return {
        'estado': 'normal',
        'mensaje': (
            f'Mantenimiento al dí­a. '
            f'Faltan aproximadamente '
            f'{kilometros_restantes} km.'
        ),
        'kilometros_recorridos': kilometros_recorridos,
        'kilometros_restantes': kilometros_restantes,
        'kilometros_excedidos': 0
    }

@app.context_processor
def variables_globales():
    return {
        "total_notificaciones": 0,
        "notificaciones": []
    }

csrf = CSRFProtect(app)

from flask_wtf.csrf import generate_csrf

# ==========================================
# CONFIGURACIÓN DE MANTENIMIENTO
# ==========================================

INTERVALO_MANTENIMIENTO = 3000


def calcular_estado_mantenimiento(moto):

    kilometraje_actual = moto.kilometraje_actual or 0

    ultimo_mantenimiento = (
        moto.kilometraje_ultimo_mantenimiento or 0
    )

    proximo_mantenimiento = (
        ultimo_mantenimiento + INTERVALO_MANTENIMIENTO
    )

    kilometros_restantes = (
        proximo_mantenimiento - kilometraje_actual
    )

    # ==========================================
    # MANTENIMIENTO VENCIDO
    # ==========================================

    if kilometros_restantes <= 0:

        estado = 'Vencido'
        kilometros_excedidos = abs(kilometros_restantes)

    # ==========================================
    # MANTENIMIENTO PRÓXIMO
    # ==========================================

    elif kilometros_restantes <= 500:

        estado = 'Próximo'
        kilometros_excedidos = 0

    # ==========================================
    # MANTENIMIENTO AL DíA
    # ==========================================

    else:

        estado = 'Normal'
        kilometros_excedidos = 0

    return {
        'estado': estado,
        'proximo_mantenimiento': proximo_mantenimiento,
        'kilometros_restantes': max(kilometros_restantes, 0),
        'kilometros_excedidos': kilometros_excedidos
    }

@app.route('/marcar_notificacion_leida/<notificacion_id>')
@login_required
def marcar_notificacion_leida(notificacion_id):

    # ==========================================
    # NOTIFICACIONES GUARDADAS EN BASE DE DATOS
    # ==========================================

    if notificacion_id.isdigit():

        notificacion = Notificacion.query.filter_by(
            id=int(notificacion_id),
            usuario_id=current_user.id
        ).first()

        if notificacion:

            notificacion.leida = True
            db.session.commit()

            if notificacion.url:
                return redirect(notificacion.url)

        return redirect(url_for('admin_panel'))

    # ==========================================
    # NOTIFICACIONES ANTIGUAS
    # ==========================================

    notificaciones_leidas = session.get(
        'notificaciones_leidas',
        []
    )

    if notificacion_id not in notificaciones_leidas:
        notificaciones_leidas.append(notificacion_id)

    session['notificaciones_leidas'] = notificaciones_leidas

    # ==========================================
    # DESTINO
    # ==========================================

    if notificacion_id.startswith('stock_'):
        return redirect(
            url_for('catalogo_precios', filtro='bajo')
        )

    if notificacion_id.startswith('cita_'):
        return redirect(
            url_for('panel_recepcionista')
        )

    if notificacion_id.startswith('solicitud_'):
        partes = notificacion_id.split('_')

        if len(partes) >= 2:
            return redirect(
                url_for(
                    'editar_orden_trabajo',
                    orden_id=int(partes[1])
                )
            )

    return redirect(url_for('admin_panel'))

@app.context_processor
def inject_csrf_token():
    return dict(csrf_token=generate_csrf)

db = SQLAlchemy(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Por favor inicia sesión para acceder a esta página'
login_manager.login_message_category = 'warning'

from sqlalchemy import text

with app.app_context():
    conexion = db.session.execute(
        text("SELECT current_database(), current_user, inet_server_port()")
    ).fetchone()

    print("======================================")
    print("BASE DE DATOS:", conexion[0])
    print("USUARIO:", conexion[1])
    print("PUERTO:", conexion[2])
    print("======================================")

    columnas = db.session.execute(
    text("""
        SELECT column_name
        FROM information_schema.columns
        WHERE table_schema = 'public'
        AND table_name = 'notificaciones'
        ORDER BY ordinal_position
    """)
).fetchall()

print("COLUMNAS DE NOTIFICACIONES:")
for columna in columnas:
    print("-", columna[0])

print("======================================")

# ==========================================
#                  MODELOS
# ==========================================

class Usuario(UserMixin, db.Model):
    __tablename__ = 'usuarios'
    id = db.Column(db.Integer, primary_key=True)
    nombre_usuario = db.Column(db.String(80), unique=True, nullable=False)
    nombre_completo = db.Column(db.String(120))
    password_hash = db.Column(db.String(200), nullable=False)
    rol = db.Column(db.String(20), nullable=False)
    ordenes_trabajo = db.relationship('OrdenTrabajo', backref='mecanico', lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Cliente(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    tipo_documento = db.Column(db.String(20))
    numero_documento = db.Column(db.String(30))
    nombre = db.Column(db.String(50), nullable=False)
    email = db.Column(db.String(100))
    telefono = db.Column(db.String(20))
    motocicletas = db.relationship('Motocicleta', backref='cliente', lazy=True)
    reservas = db.relationship('ReservaServicio', backref='cliente', lazy=True)

class Motocicleta(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    marca = db.Column(db.String(50), nullable=False)
    modelo = db.Column(db.String(50))
    placa = db.Column(db.String(10), unique=True)
    numero_motor = db.Column(db.String(50))
    cliente_id = db.Column(db.Integer, db.ForeignKey('cliente.id'), nullable=False)

    # Kilometraje para el sistema de mantenimiento
    kilometraje_actual = db.Column(db.Integer, default=0, nullable=False)
    kilometraje_ultimo_mantenimiento = db.Column(db.Integer, default=0, nullable=False)

    reservas = db.relationship('ReservaServicio', backref='motocicleta', lazy=True)


class HistorialKilometraje(db.Model):
    __tablename__ = 'historial_kilometraje'

    id = db.Column(db.Integer, primary_key=True)
    motocicleta_id = db.Column(
        db.Integer,
        db.ForeignKey('motocicleta.id', ondelete='CASCADE'),
        nullable=False
    )
    kilometraje = db.Column(db.Integer, nullable=False)
    fecha_registro = db.Column(
        db.DateTime,
        nullable=False,
        server_default=db.func.current_timestamp()
    )
    motivo = db.Column(db.String(100))

    motocicleta = db.relationship(
        'Motocicleta',
        backref=db.backref('historial_kilometraje', lazy=True)
    )

class HistorialMantenimiento(db.Model):
    __tablename__ = 'historial_mantenimientos'

    id = db.Column(db.Integer, primary_key=True)

    motocicleta_id = db.Column(
        db.Integer,
        db.ForeignKey('motocicleta.id'),
        nullable=False
    )

    orden_trabajo_id = db.Column(
        db.Integer,
        db.ForeignKey('ordenes_trabajo.id'),
        nullable=False
    )

    kilometraje = db.Column(
        db.Integer,
        nullable=False
    )

    fecha = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        nullable=False
    )

    descripcion = db.Column(db.Text)

    motocicleta = db.relationship(
        'Motocicleta',
        backref=db.backref(
            'historial_mantenimientos',
            lazy=True
        )
    )

    orden_trabajo = db.relationship(
        'OrdenTrabajo',
        backref=db.backref(
            'historial_mantenimiento',
            uselist=False
        )
    )

class Servicio(db.Model):
    __tablename__ = 'servicios'
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False, unique=True)
    codigo = db.Column(db.String(20), unique=True)
    descripcion = db.Column(db.Text)
    precio = db.Column(db.Numeric(10, 2), default=0.00)
    es_adicional = db.Column(db.Boolean, default=False)
    reservas = db.relationship('ReservaServicio', backref='tipo_servicio_rel', lazy=True)

class ReservaServicio(db.Model):
    __tablename__ = 'reservas_servicio'
    id = db.Column(db.Integer, primary_key=True)
    nombre_cliente = db.Column(db.String(50), nullable=False)
    email = db.Column(db.String(100))
    telefono = db.Column(db.String(20))
    fecha_hora = db.Column(db.DateTime, nullable=False)
    mensaje = db.Column(db.Text)
    tipo_servicio = db.Column(db.Integer, db.ForeignKey('servicios.id'), nullable=False)
    motocicleta_id = db.Column(db.Integer, db.ForeignKey('motocicleta.id'))
    cliente_id = db.Column(db.Integer, db.ForeignKey('cliente.id'))
    estado = db.Column(db.String(50), default='Pendiente')

    ordenes_trabajo = db.relationship(
        'OrdenTrabajo',
        backref='reserva_servicio',
        lazy=True
    )

class OrdenTrabajo(db.Model):
    __tablename__ = 'ordenes_trabajo'
    id = db.Column(db.Integer, primary_key=True)
    reserva_servicio_id = db.Column(db.Integer, db.ForeignKey('reservas_servicio.id'), nullable=False)
    mecanico_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=True)
    mecanico_nombre_historico = db.Column(db.String(120))
    diagnostico = db.Column(db.Text)
    costo_estimado = db.Column(db.Numeric(10, 2), default=Decimal('0.00'))
    abono = db.Column(db.Numeric(10, 2), default=Decimal('0.00'))
    estado = db.Column(db.String(50), default='Pendiente')
    fecha_inicio = db.Column(db.DateTime, default=datetime.utcnow)
    fecha_fin = db.Column(db.DateTime)
    
    # Relación con servicios adicionales
    servicios_adicionales = db.relationship('Servicio', 
                                          secondary='servicios_adicionales_orden',
                                          lazy='joined',
                                          backref=db.backref('ordenes_trabajo', lazy='dynamic'))
    
    # Relación con repuestos
    repuestos = db.relationship('RepuestoOrdenTrabajo', 
                               back_populates='orden_trabajo',
                               cascade='all, delete-orphan')
    
    # Relación con la factura
    factura = db.relationship('Factura', backref='orden_trabajo', uselist=False)

class RepuestoOrdenTrabajo(db.Model):
    __tablename__ = 'repuestos_orden_trabajo'

    id = db.Column(db.Integer, primary_key=True)

    orden_trabajo_id = db.Column(
        db.Integer,
        db.ForeignKey('ordenes_trabajo.id')
    )

    repuesto_id = db.Column(
        db.Integer,
        db.ForeignKey('repuestos.id')
    )

    cantidad = db.Column(db.Integer, nullable=False)
    estado = db.Column(db.String(20), default='Solicitado')
    fecha_solicitud = db.Column(db.DateTime, default=datetime.utcnow)
    fecha_aprobacion = db.Column(db.DateTime)
    notas = db.Column(db.Text)

    orden_trabajo = db.relationship(
        'OrdenTrabajo',
        back_populates='repuestos'
    )

    repuesto = db.relationship('Repuesto')


# ← LA CLASE TERMINA AQUÍ


class Notificacion(db.Model):
    __tablename__ = 'notificaciones'

    id = db.Column(db.Integer, primary_key=True)

    usuario_id = db.Column(
        db.Integer,
        db.ForeignKey('usuarios.id'),
        nullable=False
    )

    titulo = db.Column(db.String(100), nullable=False)
    texto = db.Column(db.String(255), nullable=False)

    icono = db.Column(db.String(50))
    url = db.Column(db.String(255))

    leida = db.Column(db.Boolean, default=False)

    fecha = db.Column(db.DateTime, default=datetime.utcnow)

    usuario = db.relationship(
        'Usuario',
        backref='notificaciones'
    )


# Tabla intermedia para servicios adicionales
servicios_adicionales_orden = db.Table('servicios_adicionales_orden',
    db.Column('orden_trabajo_id', db.Integer, db.ForeignKey('ordenes_trabajo.id', ondelete='CASCADE'), primary_key=True),
    db.Column('servicio_id', db.Integer, db.ForeignKey('servicios.id', ondelete='CASCADE'), primary_key=True),
    db.Column('fecha_agregado', db.DateTime, default=datetime.utcnow)
)

class DetalleRepuesto(db.Model):
    __tablename__ = 'detalles_repuesto'
    id = db.Column(db.Integer, primary_key=True)
    factura_id = db.Column(db.Integer, db.ForeignKey('facturas.id'), nullable=False)
    nombre_repuesto = db.Column(db.String(100), nullable=False)
    cantidad = db.Column(db.Integer, nullable=False)
    precio_unitario = db.Column(db.Numeric(10, 2), nullable=False)
    
    # Relación con la factura
    factura = db.relationship('Factura', backref='detalles_repuestos')

class Factura(db.Model):
    __tablename__ = 'facturas'
    id = db.Column(db.Integer, primary_key=True)
    numero_factura = db.Column(db.String(20), unique=True, nullable=False)
    fecha_emision = db.Column(db.DateTime, default=datetime.utcnow)
    orden_trabajo_id = db.Column(db.Integer, db.ForeignKey('ordenes_trabajo.id'), nullable=False)
    subtotal = db.Column(db.Numeric(10, 2), nullable=False)
    iva = db.Column(db.Numeric(10, 2), nullable=False)
    total = db.Column(db.Numeric(10, 2), nullable=False)
    mano_obra = db.Column(db.Numeric(10, 2), default=0.00)
    estado = db.Column(db.String(20), default='Pendiente')  # Pendiente, Pagada, Anulada
    metodo_pago = db.Column(db.String(50))
    notas = db.Column(db.Text)

# ==========================================
#                 FORMULARIOS
# ==========================================

class ClienteForm(FlaskForm):
    tipo_documento = SelectField(
        'Tipo de documento',
        choices=[
            ('CC', 'Cédula de ciudadanía'),
            ('CE', 'Cédula de extranjería'),
            ('NIT', 'NIT'),
            ('Pasaporte', 'Pasaporte')
        ],
        validators=[DataRequired(message='Seleccione el tipo de documento')]
    )
    numero_documento = StringField(
        'Número de documento o NIT',
        validators=[
            DataRequired(message='El número de documento es obligatorio'),
            Length(max=30)
        ]
    )
    nombre = StringField('Nombre', validators=[DataRequired(message='El nombre es obligatorio')])
    email = EmailField('Email', validators=[DataRequired(message='El email es obligatorio'), Email(message='Ingrese un email válido')])
    telefono = TelField('Teléfono', validators=[DataRequired(message='El teléfono es obligatorio')])

    marca = StringField('Marca de la Moto', validators=[DataRequired(message='La marca es obligatoria')])
    modelo = StringField('Modelo de la Moto', validators=[DataRequired(message='El modelo es obligatorio')])
    placa = StringField('Placa', validators=[DataRequired(message='La placa es obligatoria')])
    kilometraje_actual = IntegerField(
        'Kilometraje Actual',
        validators=[DataRequired(), NumberRange(min=0)]
    )

class MotoForm(FlaskForm):
    marca = StringField('Marca', validators=[DataRequired()])
    modelo = StringField('Modelo', validators=[DataRequired()])
    placa = StringField('Placa', validators=[DataRequired()])

    kilometraje_actual = IntegerField(
        'Kilometraje Actual',
        validators=[DataRequired(), NumberRange(min=0)]
    )

class KilometrajeForm(FlaskForm):
    kilometraje = IntegerField(
        'Kilometraje',
        validators=[DataRequired(), NumberRange(min=0)]
    )
    motivo = StringField(
        'Motivo',
        validators=[Optional(), Length(max=100)]
    )
    submit = SubmitField('Registrar kilometraje')

class CitaForm(FlaskForm):
    cliente_id = StringField('Cliente', validators=[DataRequired()])
    motocicleta_id = StringField('Motocicleta', validators=[DataRequired()])
    fecha = StringField('Fecha', validators=[DataRequired()])
    hora = StringField('Hora', validators=[DataRequired()])
    tipo_servicio = StringField('Tipo de Servicio', validators=[DataRequired()])
    mensaje = StringField('Mensaje o Notas', validators=[Optional()])

class CitaPublicaForm(FlaskForm):
    nombre = StringField('Nombre', validators=[DataRequired(message='El nombre es obligatorio')])
    email = EmailField('Email', validators=[DataRequired(message='El email es obligatorio'), Email(message='Ingrese un email válido')])
    telefono = StringField('Teléfono', validators=[DataRequired(message='El teléfono es obligatorio')])
    marca_moto = StringField('Marca de la Moto', validators=[DataRequired(message='La marca es obligatoria')])
    modelo_moto = StringField('Modelo de la Moto', validators=[DataRequired(message='El modelo es obligatorio')])
    placa = StringField('Placa', validators=[DataRequired(message='La placa es obligatoria')])
    numero_motor = StringField('Número de Motor', validators=[DataRequired(message='El número de motor es obligatorio')])
    fecha = StringField('Fecha', validators=[DataRequired(message='La fecha es obligatoria')])
    hora = StringField('Hora', validators=[DataRequired(message='La hora es obligatoria')])
    tipo_servicio = StringField('Tipo de Servicio', validators=[DataRequired(message='El tipo de servicio es obligatorio')])
    mensaje = TextAreaField('Mensaje o Notas Adicionales')

class Repuesto(db.Model):
    __tablename__ = 'repuestos'
    id = db.Column(db.Integer, primary_key=True)
    codigo = db.Column(db.String(20), unique=True, nullable=False)
    nombre = db.Column(db.String(100), nullable=False)
    descripcion = db.Column(db.Text)
    precio = db.Column(db.Numeric(10, 2), nullable=False)
    stock = db.Column(db.Integer, default=0)
    stock_minimo = db.Column(db.Integer, default=5)
    fecha_actualizacion = db.Column(db.DateTime, default=datetime.utcnow)

class MovimientoRepuesto(db.Model):
    __tablename__ = 'movimientos_repuestos'
    
    id = db.Column(db.Integer, primary_key=True)
    repuesto_id = db.Column(db.Integer, db.ForeignKey('repuestos.id'), nullable=False)
    tipo_movimiento = db.Column(db.String(20), nullable=False)  # entrada/salida
    cantidad = db.Column(db.Integer, nullable=False)
    motivo = db.Column(db.String(200), nullable=False)
    fecha = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=False)
    usuario_nombre_historico = db.Column(db.String(120))
    
    repuesto = db.relationship('Repuesto', backref=db.backref('movimientos', lazy=True))
    usuario = db.relationship('Usuario', backref=db.backref('movimientos_repuestos', lazy=True))

class RepuestoForm(FlaskForm):
    codigo = StringField('Código', validators=[DataRequired(message='El código es obligatorio')])
    nombre = StringField('Nombre', validators=[DataRequired(message='El nombre es obligatorio')])
    descripcion = TextAreaField('Descripción')
    precio = StringField('Precio', validators=[DataRequired(message='El precio es obligatorio')])
    stock = StringField('Stock Inicial', validators=[DataRequired(message='El stock es obligatorio')])
    stock_minimo = StringField('Stock Mínimo', validators=[DataRequired(message='El stock mínimo es obligatorio')], default='5')

@login_manager.user_loader
def load_user(user_id):
    return Usuario.query.get(int(user_id))

# ==========================================
#               DATOS INICIALES
# ==========================================

repuestos_iniciales = [
    {'codigo': 'ACE-10W40', 'nombre': 'Aceite Motor 10W40', 'descripcion': 'Aceite sintético para motor 4T', 'precio': 45000.00, 'stock': 20, 'stock_minimo': 5},
    {'codigo': 'FIL-ACE', 'nombre': 'Filtro de Aceite', 'descripcion': 'Filtro de aceite universal', 'precio': 15000.00, 'stock': 30, 'stock_minimo': 10},
    {'codigo': 'BUJ-NGK', 'nombre': 'Bujía NGK', 'descripcion': 'Bujía NGK estándar', 'precio': 12000.00, 'stock': 50, 'stock_minimo': 15},
    {'codigo': 'KIT-PIS', 'nombre': 'Kit de Pistón', 'descripcion': 'Kit completo de pistón con anillos', 'precio': 180000.00, 'stock': 8, 'stock_minimo': 2},
    {'codigo': 'KIT-CIL', 'nombre': 'Kit de Cilindro', 'descripcion': 'Kit de cilindro completo con camisa', 'precio': 250000.00, 'stock': 6, 'stock_minimo': 2},
    {'codigo': 'BAL-MOT', 'nombre': 'Balancines', 'descripcion': 'Juego de balancines de motor', 'precio': 85000.00, 'stock': 12, 'stock_minimo': 3}
]

servicios_iniciales = [
    {'nombre': 'Mantenimiento Preventivo', 'codigo': 'MANT-PREV', 'descripcion': 'Servicio de mantenimiento preventivo completo', 'precio': 50000.00, 'es_adicional': False},
    {'nombre': 'Alistamiento para CDA', 'codigo': 'CDA', 'descripcion': 'Preparación para revisión técnico-mecánica', 'precio': 80000.00, 'es_adicional': False},
    {'nombre': 'Reparaciones Eléctricas', 'codigo': 'REP-ELEC', 'descripcion': 'Servicio de reparación del sistema eléctrico', 'precio': 100000.00, 'es_adicional': False}
]

def init_db():
    with app.app_context():
        try:
            print("Inicializando la base de datos...")
            db.create_all()
            from sqlalchemy import inspect, text as sa_text
            inspector = inspect(db.engine)
            if inspector.has_table("ordenes_trabajo"):
                cols = {c["name"] for c in inspector.get_columns("ordenes_trabajo")}
                if "costo_estimado" not in cols:
                    db.session.execute(sa_text("ALTER TABLE ordenes_trabajo ADD COLUMN costo_estimado NUMERIC(10, 2) DEFAULT 0.00"))
                if "abono" not in cols:
                    db.session.execute(sa_text("ALTER TABLE ordenes_trabajo ADD COLUMN abono NUMERIC(10, 2) DEFAULT 0.00"))
                db.session.commit()
            print("Creando usuarios iniciales...")

            if not Usuario.query.filter_by(nombre_usuario='admin').first():
                admin = Usuario(nombre_usuario='admin', rol='admin')
                admin.set_password('admin123')
                db.session.add(admin)
                print("Usuario admin creado")

            if not Usuario.query.filter_by(nombre_usuario='recepcionista').first():
                recepcionista = Usuario(
                    nombre_usuario='recepcionista',
                    rol='recepcionista'
                )
                recepcionista.set_password('recepcionista123')
                db.session.add(recepcionista)
                print("Usuario recepcionista creado")

            if not Usuario.query.filter_by(nombre_usuario='mecanico').first():
                mecanico = Usuario(
                    nombre_usuario='mecanico',
                    rol='mecanico'
                )
                mecanico.set_password('mecanico123')
                db.session.add(mecanico)
                print("Usuario técnico creado")

            db.session.commit()

            print("Creando servicios iniciales...")
            servicios_creados = 0

            for servicio_data in servicios_iniciales:
                if not Servicio.query.filter_by(
                    codigo=servicio_data['codigo']
                ).first():

                    try:
                        servicio = Servicio(**servicio_data)
                        db.session.add(servicio)
                        db.session.commit()
                        servicios_creados += 1

                    except Exception as e:
                        db.session.rollback()
                        print(
                            f"Error al crear servicio "
                            f"{servicio_data['codigo']}: {str(e)}"
                        )

            if servicios_creados > 0:
                print(f"{servicios_creados} servicios creados")

            print("Creando repuestos iniciales...")
            repuestos_creados = 0

            for repuesto_data in repuestos_iniciales:
                if not Repuesto.query.filter_by(
                    codigo=repuesto_data['codigo']
                ).first():

                    try:
                        repuesto = Repuesto(**repuesto_data)
                        db.session.add(repuesto)
                        db.session.commit()
                        repuestos_creados += 1

                    except Exception as e:
                        db.session.rollback()
                        print(
                            f"Error al crear repuesto "
                            f"{repuesto_data['codigo']}: {str(e)}"
                        )

            if repuestos_creados > 0:
                print(f"{repuestos_creados} repuestos creados")

            print("Base de datos inicializada correctamente")

        except Exception as e:
            db.session.rollback()
            print(f"Error al inicializar la base de datos: {str(e)}")
            raise


def crear_notificacion(usuario_id, titulo, texto, icono, url):
    notificacion = Notificacion(
        usuario_id=usuario_id,
        titulo=titulo,
        texto=texto,
        icono=icono,
        url=url,
        leida=False
    )

    db.session.add(notificacion)
    db.session.commit()

# ==========================================
#                   RUTAS
# ==========================================

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        nombre_usuario = (request.form.get('nombre_usuario') or '').strip()
        password = request.form.get('password') or ''
        
        print(f"Intento de login - Usuario: {nombre_usuario!r}")
        user = Usuario.query.filter_by(nombre_usuario=nombre_usuario).first()
        
        if user and user.id != 3 and user.check_password(password):
            login_user(user)
            print(f"Login exitoso - Usuario: {nombre_usuario}, Rol: {user.rol}")
            
            if user.rol and user.rol.lower() in ('admin', 'administrador'):
                return redirect(url_for('admin_panel'))
            elif user.rol.lower() == 'recepcionista':
                return redirect(url_for('panel_recepcionista'))
            elif user.rol.lower() == 'mecanico':
                return redirect(url_for('panel_mecanico'))
        else:
            print("Login fallido - Usuario no encontrado o contraseña incorrecta")
        
        flash('Usuario o contraseña incorrectos', 'error')

    return render_template('login.html')

@app.route('/admin_panel')
@login_required
@roles_required('admin')
def admin_panel():

    buscar = request.args.get('buscar', '').strip()

    usuarios = Usuario.query.all()

    consulta_ordenes = OrdenTrabajo.query.options(
        db.joinedload(OrdenTrabajo.servicios_adicionales),
        db.joinedload(OrdenTrabajo.reserva_servicio),
        db.joinedload(OrdenTrabajo.mecanico)
    )

    if buscar:
        print("========== BUSCANDO ==========")
        print("Texto:", buscar)

    consulta_ordenes = consulta_ordenes.join(
        ReservaServicio
    ).filter(
        ReservaServicio.nombre_cliente.ilike(f"%{buscar}%")
    )

    ordenes_trabajo = consulta_ordenes.filter(
    OrdenTrabajo.estado.in_([
        'Pendiente',
        'En Proceso',
        'Finalizada',
        'Finalizado sin servicios',
        'Completado'
    ])
).order_by(
    OrdenTrabajo.fecha_inicio.desc()
).all()

    citas_pendientes = ReservaServicio.query.filter_by(
        estado='Pendiente'
    ).order_by(
        ReservaServicio.fecha_hora
    ).all()

    facturas = Factura.query.order_by(
        Factura.fecha_emision.desc()
    ).all()

    ultimas_ordenes = OrdenTrabajo.query.order_by(
        OrdenTrabajo.id.desc()
    ).limit(5).all()

    ordenes_listas_entrega = OrdenTrabajo.query.join(
    Factura,
    Factura.orden_trabajo_id == OrdenTrabajo.id
).filter(
    OrdenTrabajo.estado == 'Completado',
    Factura.estado == 'Pagada'
).all()

    solicitudes_repuestos = RepuestoOrdenTrabajo.query.options(
        db.joinedload(RepuestoOrdenTrabajo.repuesto),
        db.joinedload(RepuestoOrdenTrabajo.orden_trabajo)
    ).order_by(
        RepuestoOrdenTrabajo.fecha_solicitud.desc()
    ).all()

    stats = {
        'ordenes_activas': len([
            o for o in ordenes_trabajo
            if o.estado in ['Pendiente', 'En Proceso']
        ]),
        'ordenes_finalizadas': len([
    o for o in ordenes_trabajo
    if o.estado in [
        'Completado',
        'Finalizada',
        'Finalizado sin servicios'
    ]
]),
        'citas_pendientes': len(citas_pendientes),
        'facturas_pendientes': len([
            f for f in facturas if f.estado == 'Pendiente'
        ]),
        'facturas_pagadas': len([
            f for f in facturas if f.estado == 'Pagada'
        ]),
        'facturas_anuladas': len([
            f for f in facturas if f.estado == 'Anulada'
        ])
    }

    # ==========================
    # DASHBOARD
    # ==========================

    total_clientes = Cliente.query.count()
    total_motos = Motocicleta.query.count()
    total_repuestos = Repuesto.query.count()

    stock_bajo = Repuesto.query.filter(
        Repuesto.stock <= Repuesto.stock_minimo
    ).count()

    alertas_stock = Repuesto.query.filter(
        Repuesto.stock <= Repuesto.stock_minimo
    ).order_by(
        Repuesto.stock.asc()
    ).all()

    ingresos_totales = db.session.query(
        db.func.coalesce(db.func.sum(Factura.total), 0)
    ).filter(
        Factura.estado == 'Pagada'
    ).scalar()

    # ==========================
    # DATOS PARA GRíFICAS
    # ==========================

    grafica_ordenes = [
        stats['ordenes_activas'],
        stats['ordenes_finalizadas']
    ]

    grafica_facturas = [
        stats['facturas_pagadas'],
        stats['facturas_pendientes'],
        stats['facturas_anuladas']
    ]

    # ==========================
    # INGRESOS POR MES
    # ==========================

    ingresos_mes = defaultdict(float)

    facturas_pagadas = Factura.query.filter_by(
        estado="Pagada"
    ).all()

    for factura in facturas_pagadas:
        mes = factura.fecha_emision.strftime("%b")
        ingresos_mes[mes] += float(factura.total)

    meses = list(ingresos_mes.keys())
    totales_mes = list(ingresos_mes.values())

    # ==========================
    # NOTIFICACIONES
    # ==========================

    notificaciones_db = Notificacion.query.filter_by(
        usuario_id=current_user.id,
        leida=False
    ).order_by(
        Notificacion.fecha.desc()
    ).all()

    notificaciones = []

    for n in notificaciones_db:
        notificaciones.append({
            "id": n.id,
            "icono": n.icono,
            "texto": n.texto,
            "url": n.url
        })

    total_notificaciones = len(notificaciones)

    print("===================================")
    print("USUARIO:", current_user.nombre_usuario)
    print("ID USUARIO:", current_user.id)
    print("TOTAL NOTIFICACIONES NO LEíDAS:", total_notificaciones)

    for n in notificaciones:
        print(n)

    print("===================================")

    # ==========================
    # MOSTRAR PANEL
    # ==========================

    return render_template(
        'admin_panel.html',
        usuarios=usuarios,
        ordenes_trabajo=ordenes_trabajo,
        ordenes_listas_entrega=ordenes_listas_entrega,
        citas_pendientes=citas_pendientes,
        facturas=facturas,
        solicitudes_repuestos=solicitudes_repuestos,
        stats=stats,
        total_clientes=total_clientes,
        total_motos=total_motos,
        total_repuestos=total_repuestos,
        stock_bajo=stock_bajo,
        ingresos_totales=ingresos_totales,
        grafica_ordenes=grafica_ordenes,
        grafica_facturas=grafica_facturas,
        meses=meses,
        totales_mes=totales_mes,
        alertas_stock=alertas_stock,
        ultimas_ordenes=ultimas_ordenes,
        notificaciones=notificaciones,
        total_notificaciones=total_notificaciones
    )

@app.route('/ingresos')
@login_required
@roles_required('admin')
def ingresos():

    facturas_pagadas = Factura.query.filter_by(
        estado='Pagada'
    ).order_by(
        Factura.fecha_emision.desc()
    ).all()

    ingresos_totales = sum(
        factura.total for factura in facturas_pagadas
    )

    return render_template(
        'ingresos.html',
        facturas=facturas_pagadas,
        ingresos_totales=ingresos_totales
    )

@app.route('/registrar_usuario', methods=['POST'])
@login_required
@roles_required('admin')
def registrar_usuario():
    try:
        nombre_usuario = request.form.get('nombre_usuario')
        nombre_completo = request.form.get('nombre_completo', '').strip()
        password = request.form.get('password')
        rol = request.form.get('rol')

        if not all([nombre_usuario, password, rol]):
            flash('Todos los campos son requeridos', 'danger')
            return redirect(url_for('admin_panel'))

        usuario_existente = Usuario.query.filter_by(nombre_usuario=nombre_usuario).first()
        if usuario_existente:
            flash('El nombre de usuario ya está en uso', 'danger')
            return redirect(url_for('admin_panel'))

        nuevo_usuario = Usuario(
            nombre_usuario=nombre_usuario,
            nombre_completo=nombre_completo,
            rol=rol
        )
        nuevo_usuario.set_password(password)

        db.session.add(nuevo_usuario)
        db.session.commit()

        flash(f'Usuario {nombre_usuario} registrado exitosamente como {rol}', 'success')
        return redirect(url_for('admin_panel'))

    except Exception as e:
        db.session.rollback()
        flash('Error al registrar el usuario: ' + str(e), 'danger')
        return redirect(url_for('admin_panel'))

@app.route('/marcar_orden_entregada/<int:orden_id>', methods=['POST'])
@login_required
@roles_required('admin', 'recepcionista')
def marcar_orden_entregada(orden_id):

    try:
        orden = OrdenTrabajo.query.get_or_404(orden_id)

        if orden.estado != 'Completado':
            flash(
                'La orden debe estar Completada antes de ser entregada',
                'warning'
            )
            return redirect(url_for('panel_recepcionista'))

        orden.estado = 'Entregado'

        db.session.commit()

        flash(
            f'La orden #{orden.id} fue marcada como Entregada',
            'success'
        )

    except Exception as e:

        db.session.rollback()

        flash(
            'Error al marcar la orden como entregada: ' + str(e),
            'danger'
        )

    return redirect(url_for('panel_recepcionista'))


@app.route('/panel_recepcionista')
@login_required
@roles_required('admin', 'recepcionista')
def panel_recepcionista():

    citas_pendientes = ReservaServicio.query.filter(
        ReservaServicio.estado == 'Pendiente'
    ).order_by(
        ReservaServicio.fecha_hora
    ).all()

    ordenes_activas = OrdenTrabajo.query.filter(
        OrdenTrabajo.estado.notin_(
            ['Completado', 'Finalizado', 'Entregado', 'Anulado']
        )
    ).all()

    ordenes_finalizadas = OrdenTrabajo.query.filter(
        OrdenTrabajo.estado == 'Completado'
    ).order_by(
        OrdenTrabajo.fecha_fin.desc()
    ).all()

    ordenes_listas_entrega = OrdenTrabajo.query.join(
        Factura,
        Factura.orden_trabajo_id == OrdenTrabajo.id
    ).filter(
        OrdenTrabajo.estado == 'Completado',
        Factura.estado == 'Pagada'
    ).all()

    facturas_pendientes = Factura.query.filter(
        Factura.estado == 'Pendiente'
    ).all()

    solicitudes_repuestos = RepuestoOrdenTrabajo.query.order_by(
        RepuestoOrdenTrabajo.fecha_solicitud.desc()
    ).all()

    # ==========================
    # NOTIFICACIONES
    # ==========================

    notificaciones_db = Notificacion.query.filter_by(
        usuario_id=current_user.id,
        leida=False
    ).order_by(
        Notificacion.fecha.desc()
    ).all()

    notificaciones = []

    for n in notificaciones_db:
        notificaciones.append({
            "id": n.id,
            "icono": n.icono,
            "texto": n.texto,
            "url": n.url,
            "leida": n.leida,
            "fecha": n.fecha
        })

    total_notificaciones = len(notificaciones)

    print("TOTAL NOTIFICACIONES NO LEíDAS:", total_notificaciones)

    for n in notificaciones:
        print(n)

    return render_template(
        'panel_recepcionista.html',
        citas_pendientes=citas_pendientes,
        ordenes_activas=ordenes_activas,
        ordenes_finalizadas=ordenes_finalizadas,
        ordenes_listas_entrega=ordenes_listas_entrega,
        facturas_pendientes=facturas_pendientes,
        solicitudes_repuestos=solicitudes_repuestos,
        notificaciones=notificaciones,
        total_notificaciones=total_notificaciones
    )

@app.route('/aprobar_repuesto/<int:solicitud_id>', methods=['POST'])
@login_required
@roles_required('admin', 'recepcionista')
def aprobar_repuesto(solicitud_id):

    solicitud = RepuestoOrdenTrabajo.query.get_or_404(solicitud_id)

    # No aprobar dos veces
    if solicitud.estado == 'Aprobado':
        flash('Este repuesto ya fue aprobado.', 'warning')

    else:
        repuesto = solicitud.repuesto

        # Verificar inventario
        if repuesto.stock < solicitud.cantidad:
            flash(
                f'No hay suficiente inventario de {repuesto.nombre}. '
                f'Stock disponible: {repuesto.stock}',
                'danger'
            )

        else:
            try:
                # Descontar inventario
                repuesto.stock -= solicitud.cantidad

                # Registrar movimiento
                movimiento = MovimientoRepuesto(
                    repuesto_id=repuesto.id,
                    tipo_movimiento='Salida',
                    cantidad=solicitud.cantidad,
                    motivo=f'Orden de trabajo #{solicitud.orden_trabajo_id}',
                    usuario_id=current_user.id
                )

                db.session.add(movimiento)

                # Aprobar solicitud
                solicitud.estado = 'Aprobado'
                solicitud.fecha_aprobacion = datetime.utcnow()

                db.session.commit()

                # ==========================
                # NOTIFICAR AL MECíNICO
                # ==========================

                mecanico = solicitud.orden_trabajo.mecanico

                if mecanico:
                    crear_notificacion(
                        usuario_id=mecanico.id,
                        titulo="Solicitud de Repuesto Aprobada",
                        texto=(
                            f"Tu solicitud de {solicitud.repuesto.nombre} "
                            f"fue aprobada. Cantidad: {solicitud.cantidad}"
                        ),
                        icono="check-circle",
                        url=url_for(
                            "ver_orden_trabajo",
                            orden_id=solicitud.orden_trabajo_id
                        )
                    )

                flash(
                    f'Solicitud aprobada. Se descontaron '
                    f'{solicitud.cantidad} unidades del inventario.',
                    'success'
                )

            except Exception as e:
                db.session.rollback()
                flash(
                    f'Error al aprobar la solicitud: {str(e)}',
                    'danger'
                )

    if current_user.rol.lower() == 'admin':
        return redirect(url_for('admin_panel'))
    else:
        return redirect(url_for('panel_recepcionista'))
    
@app.route('/reabastecer_repuesto/<int:repuesto_id>', methods=['POST'])
@login_required
@roles_required('admin', 'recepcionista')
def reabastecer_repuesto(repuesto_id):

    repuesto = Repuesto.query.get_or_404(repuesto_id)

    try:
        cantidad = int(request.form.get('cantidad', 0))

        if cantidad <= 0:
            flash('La cantidad debe ser mayor que cero.', 'warning')
            return redirect(url_for('admin_panel'))

        # Aumentar inventario
        repuesto.stock += cantidad

        # Registrar movimiento
        movimiento = MovimientoRepuesto(
            repuesto_id=repuesto.id,
            tipo_movimiento='Entrada',
            cantidad=cantidad,
            motivo='Reabastecimiento de inventario',
            usuario_id=current_user.id
        )

        db.session.add(movimiento)

        db.session.commit()

        flash(
            f'Se agregaron {cantidad} unidades a {repuesto.nombre}.',
            'success'
        )

    except Exception as e:
        db.session.rollback()
        flash(str(e), 'danger')

    return redirect(url_for('admin_panel'))


@app.route('/rechazar_repuesto/<int:solicitud_id>', methods=['POST'])
@login_required
@roles_required('admin', 'recepcionista')
def rechazar_repuesto(solicitud_id):

    solicitud = RepuestoOrdenTrabajo.query.get_or_404(solicitud_id)
    estado_anterior = solicitud.estado

    if estado_anterior == 'Rechazado':
        flash('Esta solicitud ya fue rechazada.', 'warning')
        if current_user.rol.lower() == 'admin':
            return redirect(url_for('admin_panel'))
        return redirect(url_for('panel_recepcionista'))

    try:
        if estado_anterior == 'Aprobado' and solicitud.repuesto:
            repuesto = solicitud.repuesto
            repuesto.stock += solicitud.cantidad
            repuesto.fecha_actualizacion = datetime.now(timezone.utc)

            movimiento = MovimientoRepuesto(
                repuesto_id=repuesto.id,
                tipo_movimiento='Entrada',
                cantidad=solicitud.cantidad,
                motivo=(
                    f'Reversion por rechazo de solicitud #{solicitud.id} '
                    f'(Orden #{solicitud.orden_trabajo_id})'
                ),
                usuario_id=current_user.id
            )
            db.session.add(movimiento)

        solicitud.estado = 'Rechazado'
        db.session.commit()

        try:
            mecanico = solicitud.orden_trabajo.mecanico
            if mecanico:
                crear_notificacion(
                    usuario_id=mecanico.id,
                    titulo="Solicitud de Repuesto Rechazada",
                    texto=f"Tu solicitud de {solicitud.repuesto.nombre} fue rechazada",
                    icono="times-circle",
                    url=url_for(
                        "ver_orden_trabajo",
                        orden_id=solicitud.orden_trabajo_id
                    )
                )
        except Exception as notif_err:
            print("Aviso al notificar rechazo:", notif_err)

        if estado_anterior == 'Aprobado':
            flash(
                f'Solicitud rechazada. Se devolvieron {solicitud.cantidad} unidades al inventario.',
                'success'
            )
        else:
            flash('Solicitud de repuesto rechazada', 'success')

    except Exception as e:
        db.session.rollback()
        flash(
            'Error al rechazar la solicitud: ' + str(e),
            'danger'
        )

    if current_user.rol.lower() == 'admin':
        return redirect(url_for('admin_panel'))
    else:
        return redirect(url_for('panel_recepcionista'))
@app.route('/panel_mecanico')
@login_required
@roles_required('mecanico')
def panel_mecanico():

    ordenes_trabajo = OrdenTrabajo.query.filter_by(
        mecanico_id=current_user.id
    ).order_by(
        OrdenTrabajo.fecha_inicio.desc()
    ).all()

    ordenes_pendientes = OrdenTrabajo.query.filter_by(
        mecanico_id=current_user.id,
        estado='Pendiente'
    ).count()

    ordenes_proceso = OrdenTrabajo.query.filter_by(
        mecanico_id=current_user.id,
        estado='En Proceso'
    ).count()

    ordenes_completadas = OrdenTrabajo.query.filter_by(
        mecanico_id=current_user.id,
        estado='Completado'
    ).count()

    # ==========================
    # NOTIFICACIONES
    # ==========================

    notificaciones_db = Notificacion.query.filter_by(
        usuario_id=current_user.id,
        leida=False
    ).order_by(
        Notificacion.fecha.desc()
    ).all()

    notificaciones = []

    for n in notificaciones_db:
        notificaciones.append({
            "id": n.id,
            "icono": n.icono,
            "texto": n.texto,
            "url": n.url
        })

    total_notificaciones = len(notificaciones)

    print("===================================")
    print("USUARIO:", current_user.nombre_usuario)
    print("ID USUARIO:", current_user.id)
    print("TOTAL NOTIFICACIONES NO LEíDAS:", total_notificaciones)

    for n in notificaciones:
        print(n)

    print("===================================")

    return render_template(
        'panel_mecanico.html',
        ordenes_trabajo=ordenes_trabajo,
        ordenes_pendientes=ordenes_pendientes,
        ordenes_proceso=ordenes_proceso,
        ordenes_completadas=ordenes_completadas,
        notificaciones=notificaciones,
        total_notificaciones=total_notificaciones
    )

@app.route('/mecanico/ordenes/<estado>')
@login_required
@roles_required('mecanico')
def ordenes_mecanico(estado):

    estados_permitidos = {
        'pendientes': 'Pendiente',
        'proceso': 'En Proceso',
        'completadas': 'Completado'
    }

    if estado not in estados_permitidos:
        flash('Estado de órdenes no válido.', 'warning')
        return redirect(url_for('panel_mecanico'))

    estado_busqueda = estados_permitidos[estado]

    ordenes = OrdenTrabajo.query.filter_by(
        mecanico_id=current_user.id,
        estado=estado_busqueda
    ).order_by(
        OrdenTrabajo.fecha_inicio.desc()
    ).all()

    return render_template(
        'mecanico/ordenes.html',
        ordenes=ordenes,
        estado=estado_busqueda
    )

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route('/crear_orden_trabajo', methods=['GET', 'POST'])
@login_required
@roles_required('admin', 'recepcionista')
def crear_orden_trabajo():

    if request.method == 'GET':

        reserva_id = request.args.get('reserva_id', type=int)

        citas_pendientes = ReservaServicio.query.filter(
            ~ReservaServicio.ordenes_trabajo.any(),
            ReservaServicio.estado == 'Pendiente'
        ).order_by(
            ReservaServicio.fecha_hora
        ).all()

        from sqlalchemy import func
        mecanicos = Usuario.query.filter(
            func.lower(Usuario.rol).in_(['mecanico', 'tecnico', 'mec?nico', 't?cnico']),
            Usuario.nombre_usuario != 'mecanico'
        ).all()

        return render_template(
            'crear_orden_trabajo.html',
            citas_pendientes=citas_pendientes,
            mecanicos=mecanicos,
            reserva_id_seleccionada=reserva_id
        )

    try:

        reserva_id = request.form.get('reserva_id', type=int)
        mecanico_id = request.form.get('mecanico_id', type=int)
        diagnostico = request.form.get('diagnostico')

        # ==========================================
        # KILOMETRAJE REGISTRADO AL RECIBIR LA MOTO
        # ==========================================

        kilometraje_actual = request.form.get(
            'kilometraje_actual',
            type=int
        )

        if not all([
            reserva_id,
            mecanico_id,
            diagnostico,
            kilometraje_actual is not None
        ]):
            flash(
                'Todos los campos son requeridos',
                'danger'
            )

            return redirect(
                url_for('crear_orden_trabajo')
            )

        reserva = ReservaServicio.query.get(
            reserva_id
        )

        if not reserva or reserva.estado != 'Pendiente':
            flash(
                'La reserva seleccionada no es válida o ya no está pendiente',
                'danger'
            )

            return redirect(
                url_for('crear_orden_trabajo')
            )

        mecanico = Usuario.query.filter_by(
            id=mecanico_id,
            rol='mecanico'
        ).first()

        if not mecanico:
            flash(
                'El técnico seleccionado no existe',
                'danger'
            )

            return redirect(
                url_for('crear_orden_trabajo')
            )

        # ==========================================
        # ACTUALIZAR KILOMETRAJE DE LA MOTO
        # ==========================================

        moto = reserva.motocicleta

        if moto:
            moto.kilometraje_actual = kilometraje_actual

        # ==========================================
        # CREAR ORDEN DE TRABAJO
        # ==========================================

        def _parse_monto_2dec(raw_val, default=Decimal("0.00")):
            if raw_val is None or str(raw_val).strip() == "":
                return default.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            limpio = str(raw_val).strip().replace(",", ".")
            monto = Decimal(limpio)
            if not monto.is_finite():
                raise InvalidOperation("Monto no finito")
            return monto.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

        try:
            costo_estimado_val = _parse_monto_2dec(request.form.get("costo_estimado"))
            abono_val = _parse_monto_2dec(request.form.get("abono"))
        except InvalidOperation:
            flash(
                "El costo aproximado y el abono deben ser valores numéricos válidos.",
                "danger"
            )
            return redirect(url_for("crear_orden_trabajo"))

        if costo_estimado_val < Decimal("0.00") or abono_val < Decimal("0.00"):
            flash(
                "El costo aproximado y el abono no pueden ser negativos.",
                "danger"
            )
            return redirect(url_for("crear_orden_trabajo"))

        if costo_estimado_val > Decimal("0.00") and abono_val > costo_estimado_val:
            flash(
                "El abono no puede superar el costo aproximado.",
                "danger"
            )
            return redirect(url_for("crear_orden_trabajo"))

        nueva_orden = OrdenTrabajo(
            reserva_servicio_id=reserva.id,
            mecanico_id=mecanico.id,
            diagnostico=diagnostico,
            estado='Pendiente',
            costo_estimado=costo_estimado_val,
            abono=abono_val
        )

        reserva.estado = 'En Proceso'

        db.session.add(nueva_orden)
        db.session.commit()

        # ==========================================
        # NOTIFICAR AL MECíNICO
        # ==========================================

        crear_notificacion(
            usuario_id=mecanico.id,
            titulo='Nueva Orden de Trabajo',
            texto=(
                f'Tienes una nueva orden de trabajo '
                f'#{nueva_orden.id} asignada para el '
                f'cliente {reserva.nombre_cliente}.'
            ),
            icono='tools',
            url=url_for(
                'ver_orden_trabajo',
                orden_id=nueva_orden.id
            )
        )

        flash(
            'Orden de trabajo creada exitosamente',
            'success'
        )

        return redirect(
            url_for('panel_recepcionista')
        )

    except Exception as e:

        db.session.rollback()

        flash(
            'Error al crear la orden de trabajo: ' + str(e),
            'danger'
        )

        return redirect(
            url_for('crear_orden_trabajo')
        )

ESTADOS_ORDEN_FINAL = (
    'Finalizada',
    'Finalizado sin servicios',
    'Completado'
)


def aplicar_cierre_orden(orden, nuevo_estado):
    if nuevo_estado not in ESTADOS_ORDEN_FINAL:
        return

    if not orden.fecha_fin:
        orden.fecha_fin = datetime.now(timezone.utc)

    reserva = orden.reserva_servicio
    if reserva:
        reserva.estado = nuevo_estado
        moto = reserva.motocicleta

        if moto:
            kilometraje_ref = moto.kilometraje_actual or 0
            moto.kilometraje_ultimo_mantenimiento = kilometraje_ref

            historial_existente = HistorialMantenimiento.query.filter_by(
                orden_trabajo_id=orden.id
            ).first()

            if not historial_existente:
                historial = HistorialMantenimiento(
                    motocicleta_id=moto.id,
                    orden_trabajo_id=orden.id,
                    kilometraje=kilometraje_ref,
                    descripcion=(
                        f'Mantenimiento realizado mediante '
                        f'orden de trabajo #{orden.id}'
                    )
                )
                db.session.add(historial)

@app.route('/actualizar_estado_orden/<int:orden_id>', methods=['POST'])
@login_required
@roles_required('mecanico')
def actualizar_estado_orden(orden_id):

    try:

        orden = OrdenTrabajo.query.get_or_404(orden_id)

        # ==========================================
        # VERIFICAR MECíNICO
        # ==========================================

        if orden.mecanico_id != current_user.id:
            flash(
                'No tienes permisos para modificar esta orden.',
                'danger'
            )
            return redirect(url_for('panel_mecanico'))

        # ==========================================
        # OBTENER NUEVO ESTADO
        # ==========================================

        nuevo_estado = request.form.get('estado')

        estados_permitidos = [
            'Pendiente',
            'En Proceso',
            'Finalizada',
            'Finalizado sin servicios',
            'Completado'
        ]

        if nuevo_estado not in estados_permitidos:
            flash(
                'Estado no válido.',
                'danger'
            )
            return redirect(url_for('panel_mecanico'))

        # ==========================================
        # GUARDAR ESTADO ANTERIOR
        # ==========================================

        estado_anterior = orden.estado

        # ==========================================
        # NO MODIFICAR ORDEN FINALIZADA
        # ==========================================

        if estado_anterior in [
            'Finalizada',
            'Finalizado sin servicios',
            'Completado'
        ]:
            flash(
                'Esta orden ya fue finalizada y no puede volver a modificarse.',
                'warning'
            )
            return redirect(url_for('panel_mecanico'))

        # ==========================================
        # ACTUALIZAR ESTADO
        # ==========================================

        orden.estado = nuevo_estado

        # ==========================================
        # SI LA ORDEN FINALIZA
        # ==========================================

        if nuevo_estado in [
            'Finalizada',
            'Finalizado sin servicios',
            'Completado'
        ]:

            orden.fecha_fin = datetime.now(timezone.utc)

            # ==========================================
            # OBTENER RESERVA
            # ==========================================

            reserva = orden.reserva_servicio

            if reserva:

                reserva.estado = nuevo_estado

                # ==========================================
                # OBTENER MOTOCICLETA
                # ==========================================

                moto = reserva.motocicleta

                print("========== PRUEBA MANTENIMIENTO ==========")
                print("ORDEN:", orden.id)
                print("RESERVA:", reserva.id)
                print("MOTO:", moto)
                print(
                    "MOTO ID:",
                    moto.id if moto else None
                )
                print(
                    "PLACA:",
                    moto.placa if moto else None
                )
                print(
                    "KILOMETRAJE:",
                    moto.kilometraje_actual if moto else None
                )
                print("===========================================")

                if moto:

                    # ==========================================
                    # ACTUALIZAR ÚLTIMO MANTENIMIENTO
                    # ==========================================

                    moto.kilometraje_ultimo_mantenimiento = (
                        moto.kilometraje_actual or 0
                    )

                    # ==========================================
                    # CREAR HISTORIAL DE MANTENIMIENTO
                    # ==========================================

                    historial = HistorialMantenimiento(
                        motocicleta_id=moto.id,
                        orden_trabajo_id=orden.id,
                        kilometraje=moto.kilometraje_actual or 0,
                        descripcion=(
                            'Mantenimiento realizado mediante '
                            f'orden de trabajo #{orden.id}'
                        )
                    )

                    db.session.add(historial)

                    print(
                        ">>> HISTORIAL DE MANTENIMIENTO CREADO"
                    )

        # ==========================================
        # GUARDAR CAMBIOS
        # ==========================================

        db.session.commit()

        # ==========================================
        # NOTIFICAR ADMIN Y RECEPCIÓN
        # ==========================================

        if estado_anterior != nuevo_estado:

            administradores = Usuario.query.filter_by(
                rol='admin'
            ).all()

            recepcionistas = Usuario.query.filter_by(
                rol='recepcionista'
            ).all()

            cliente = 'Cliente'

            if orden.reserva_servicio:
                cliente = (
                    orden.reserva_servicio.nombre_cliente
                )

            for usuario in (
                administradores + recepcionistas
            ):

                crear_notificacion(
                    usuario_id=usuario.id,
                    titulo='Estado de Orden Actualizado',
                    texto=(
                        f'La orden #{orden.id} de {cliente} '
                        f'cambió de "{estado_anterior}" '
                        f'a "{nuevo_estado}".'
                    ),
                    icono='tools',
                    url=url_for(
                        'editar_orden_trabajo',
                        orden_id=orden.id
                    )
                )

        flash(
            'Estado de la orden actualizado exitosamente.',
            'success'
        )

    except Exception as e:

        db.session.rollback()

        flash(
            'Error al actualizar el estado: ' + str(e),
            'danger'
        )

    return redirect(
        url_for('panel_mecanico')
    )


@app.route('/crear_recibo_caja/<int:orden_id>', methods=['GET', 'POST'])
@login_required
@roles_required('admin', 'recepcionista')
def crear_recibo_caja(orden_id):

    orden = OrdenTrabajo.query.get_or_404(orden_id)

    recibo_existente = Factura.query.filter_by(
        orden_trabajo_id=orden.id
    ).first()

    if recibo_existente:
        flash(
            f'Esta orden ya tiene el recibo de caja '
            f'{recibo_existente.numero_factura}.',
            'warning'
        )
        return redirect(
            url_for(
                'ver_recibo_caja',
                factura_id=recibo_existente.id
            )
        )

    repuestos_aprobados = RepuestoOrdenTrabajo.query.filter_by(
        orden_trabajo_id=orden.id,
        estado='Aprobado'
    ).all()

    dos_decimales = Decimal('0.01')
    tasa_iva = Decimal('0.19')

    total_repuestos = Decimal('0.00')
    for item in repuestos_aprobados:
        if item.repuesto:
            precio_unit = Decimal(str(item.repuesto.precio)).quantize(
                dos_decimales,
                rounding=ROUND_HALF_UP
            )
            cantidad_dec = Decimal(str(item.cantidad))
            total_repuestos += (precio_unit * cantidad_dec).quantize(
                dos_decimales,
                rounding=ROUND_HALF_UP
            )

    total_repuestos = total_repuestos.quantize(
        dos_decimales,
        rounding=ROUND_HALF_UP
    )

    valor_servicio = Decimal('0.00')
    if (
        orden.reserva_servicio and
        orden.reserva_servicio.tipo_servicio_rel
    ):
        valor_servicio = Decimal(
            str(orden.reserva_servicio.tipo_servicio_rel.precio)
        ).quantize(dos_decimales, rounding=ROUND_HALF_UP)

    if request.method == 'GET':
        ultimo_recibo = Factura.query.order_by(
            Factura.id.desc()
        ).first()

        if ultimo_recibo:
            try:
                ultimo_numero = int(
                    ultimo_recibo.numero_factura.split('-')[-1]
                )
                nuevo_numero = (
                    f"RC-{datetime.now().year}-"
                    f"{str(ultimo_numero + 1).zfill(3)}"
                )
            except (ValueError, IndexError):
                nuevo_numero = f"RC-{datetime.now().year}-001"
        else:
            nuevo_numero = f"RC-{datetime.now().year}-001"

        return render_template(
            'crear_recibo_caja.html',
            orden=orden,
            numero_factura=nuevo_numero,
            repuestos_aprobados=repuestos_aprobados,
            total_repuestos=total_repuestos,
            valor_servicio=valor_servicio
        )

    try:
        mano_obra_raw = (request.form.get('mano_obra') or '0').replace(',', '.').strip()
        mano_obra = Decimal(mano_obra_raw).quantize(
            dos_decimales,
            rounding=ROUND_HALF_UP
        )

        numero_factura = (request.form.get('numero_factura') or '').strip()
        metodo_pago = request.form.get('metodo_pago')
        notas = request.form.get('notas')

        if not numero_factura:
            flash(
                'El numero de recibo de caja es obligatorio.',
                'danger'
            )
            return redirect(
                url_for(
                    'crear_recibo_caja',
                    orden_id=orden.id
                )
            )

        if mano_obra < Decimal('0.00'):
            flash(
                'La mano de obra no puede ser negativa.',
                'danger'
            )
            return redirect(
                url_for(
                    'crear_recibo_caja',
                    orden_id=orden.id
                )
            )

        subtotal = (
            valor_servicio +
            total_repuestos +
            mano_obra
        ).quantize(dos_decimales, rounding=ROUND_HALF_UP)

        iva = (subtotal * tasa_iva).quantize(
            dos_decimales,
            rounding=ROUND_HALF_UP
        )

        total = (subtotal + iva).quantize(
            dos_decimales,
            rounding=ROUND_HALF_UP
        )

        nuevo_recibo = Factura(
            numero_factura=numero_factura,
            orden_trabajo_id=orden.id,
            subtotal=subtotal,
            iva=iva,
            total=total,
            mano_obra=mano_obra,
            estado='Pendiente',
            metodo_pago=metodo_pago,
            notas=notas
        )

        db.session.add(nuevo_recibo)
        db.session.flush()

        for item in repuestos_aprobados:
            if item.repuesto:
                precio_unit = Decimal(str(item.repuesto.precio)).quantize(
                    dos_decimales,
                    rounding=ROUND_HALF_UP
                )
                detalle = DetalleRepuesto(
                    factura_id=nuevo_recibo.id,
                    nombre_repuesto=item.repuesto.nombre,
                    cantidad=item.cantidad,
                    precio_unitario=precio_unit
                )
                db.session.add(detalle)

        db.session.commit()

        flash(
            'Recibo de caja creado exitosamente.',
            'success'
        )
        return redirect(
            url_for(
                'ver_recibo_caja',
                factura_id=nuevo_recibo.id
            )
        )

    except InvalidOperation:
        db.session.rollback()
        flash(
            'El valor de mano de obra no es valido.',
            'danger'
        )
        return redirect(
            url_for(
                'crear_recibo_caja',
                orden_id=orden.id
            )
        )

    except Exception as e:
        db.session.rollback()
        flash(
            'Error al crear el recibo de caja: ' + str(e),
            'danger'
        )
        return redirect(
            url_for(
                'crear_recibo_caja',
                orden_id=orden.id
            )
        )
@app.route('/ver_recibo_caja/<int:factura_id>')
@login_required
@roles_required('admin', 'recepcionista')
def ver_recibo_caja(factura_id):
    factura = Factura.query.get_or_404(factura_id)
    return render_template('ver_recibo_caja.html', factura=factura)

@app.route('/marcar_recibo_pagado/<int:factura_id>', methods=['POST'])
@login_required
@roles_required('admin', 'recepcionista')
def marcar_recibo_pagado(factura_id):

    try:
        factura = Factura.query.get_or_404(factura_id)

        # Evitar volver a pagar una factura ya pagada
        if factura.estado == 'Pagada':
            flash(
                'Este recibo de caja ya se encuentra pagado.',
                'warning'
            )
            return redirect(
                url_for('ver_recibo_caja', factura_id=factura.id)
            )

        # No permitir pagar una factura anulada
        if factura.estado == 'Anulada':
            flash(
                'No se puede pagar un recibo de caja anulado.',
                'danger'
            )
            return redirect(
                url_for('ver_recibo_caja', factura_id=factura.id)
            )

        factura.estado = 'Pagada'

        db.session.commit()

        flash(
            f'La factura {factura.numero_factura} fue marcada como Pagada.',
            'success'
        )

    except Exception as e:

        db.session.rollback()

        flash(
            'Error al marcar el recibo de caja como pagado: ' + str(e),
            'danger'
        )

    return redirect(
        url_for('ver_recibo_caja', factura_id=factura_id)
    )

@app.route('/editar_recibo_caja/<int:factura_id>', methods=['GET', 'POST'])
@login_required
@roles_required('admin', 'recepcionista')
def editar_recibo_caja(factura_id):
    factura = Factura.query.get_or_404(factura_id)
    
    if factura.estado == 'Pagada':
        flash('No se puede editar un recibo de caja pagado', 'danger')
        return redirect(url_for('ver_recibo_caja', factura_id=factura_id))
    
    if request.method == 'GET':
        return render_template('editar_recibo_caja.html', factura=factura)
    
    try:
        dos_decimales = Decimal('0.01')
        tasa_iva = Decimal('0.19')

        subtotal_raw = (request.form.get('subtotal') or '0').replace(',', '.').strip()
        try:
            subtotal = Decimal(subtotal_raw).quantize(dos_decimales, rounding=ROUND_HALF_UP)
        except InvalidOperation:
            flash('El subtotal ingresado no es un numero valido.', 'danger')
            return redirect(url_for('editar_recibo_caja', factura_id=factura_id))

        if subtotal < Decimal('0.00'):
            flash('El subtotal no puede ser negativo.', 'danger')
            return redirect(url_for('editar_recibo_caja', factura_id=factura_id))

        iva = (subtotal * tasa_iva).quantize(dos_decimales, rounding=ROUND_HALF_UP)
        total = (subtotal + iva).quantize(dos_decimales, rounding=ROUND_HALF_UP)

        factura.subtotal = subtotal
        factura.iva = iva
        factura.total = total
        factura.metodo_pago = request.form.get('metodo_pago')
        factura.notas = request.form.get('notas')

        db.session.commit()
        flash('Recibo de caja actualizado exitosamente', 'success')
        return redirect(url_for('ver_recibo_caja', factura_id=factura_id))

    except Exception as e:
        db.session.rollback()
        flash('Error al actualizar el recibo de caja: ' + str(e), 'danger')
        return redirect(url_for('editar_recibo_caja', factura_id=factura_id))

@app.route('/eliminar_recibo_caja/<int:factura_id>', methods=['POST'])
@login_required
@roles_required('admin', 'recepcionista')
def eliminar_recibo_caja(factura_id):
    factura = Factura.query.get_or_404(factura_id)
    
    if factura.estado == 'Pagada':
        flash('No se puede eliminar un recibo de caja pagado', 'danger')
        return redirect(url_for('ver_recibo_caja', factura_id=factura_id))
    
    try:
        factura.estado = 'Anulada'
        db.session.commit()
        flash('Recibo de caja anulado exitosamente', 'success')
        return redirect(url_for('panel_recepcionista'))

    except Exception as e:
        db.session.rollback()
        flash('Error al anular el recibo de caja: ' + str(e), 'danger')
        return redirect(url_for('ver_recibo_caja', factura_id=factura_id))

@app.route('/crear_cliente', methods=['GET', 'POST'])
@login_required
@roles_required('admin', 'recepcionista')
def crear_cliente():
    form = ClienteForm()

    if form.validate_on_submit():
        try:
            documento = form.numero_documento.data.strip()
            placa = form.placa.data.strip().upper()

            cliente_existente = Cliente.query.filter_by(
                numero_documento=documento
            ).first()

            if cliente_existente:
                flash('Este número de documento ya está registrado.', 'warning')
                return render_template('crear_cliente.html', form=form)

            moto_existente = Motocicleta.query.filter_by(
                placa=placa
            ).first()

            if moto_existente:
                flash('Esta placa ya está registrada.', 'warning')
                return render_template('crear_cliente.html', form=form)

            nuevo_cliente = Cliente(
                tipo_documento=form.tipo_documento.data,
                numero_documento=documento,
                nombre=form.nombre.data.strip(),
                email=form.email.data.strip(),
                telefono=form.telefono.data.strip()
            )

            db.session.add(nuevo_cliente)
            db.session.flush()

            nueva_moto = Motocicleta(
                marca=form.marca.data.strip(),
                modelo=form.modelo.data.strip(),
                placa=placa,
                kilometraje_actual=form.kilometraje_actual.data,
                kilometraje_ultimo_mantenimiento=form.kilometraje_actual.data,
                cliente_id=nuevo_cliente.id
            )

            db.session.add(nueva_moto)
            db.session.commit()

            flash('Cliente y motocicleta creados exitosamente', 'success')
            return redirect(url_for('listar_clientes'))

        except Exception as e:
            db.session.rollback()
            flash('Error al crear el cliente y la motocicleta: ' + str(e), 'danger')

    return render_template('crear_cliente.html', form=form)

@app.route('/eliminar_cliente/<int:cliente_id>', methods=['POST'])
@login_required
@roles_required('admin', 'recepcionista')
def eliminar_cliente(cliente_id):
    try:
        cliente = Cliente.query.get_or_404(cliente_id)
        
        if cliente.motocicletas or cliente.reservas:
            flash('No se puede eliminar el cliente porque tiene motocicletas o reservas asociadas', 'danger')
            return redirect(url_for('listar_clientes'))
        
        db.session.delete(cliente)
        db.session.commit()
        flash('Cliente eliminado exitosamente', 'success')
        
    except Exception as e:
        db.session.rollback()
        flash('Error al eliminar el cliente: ' + str(e), 'danger')
    
    return redirect(url_for('listar_clientes'))

@app.route('/registrar_moto/<int:cliente_id>', methods=['GET', 'POST'])
@login_required
@roles_required('admin', 'recepcionista')
def registrar_moto(cliente_id):
    cliente = Cliente.query.get_or_404(cliente_id)
    form = MotoForm()
    
    if form.validate_on_submit():
        try:
            placa_limpia = (form.placa.data or '').strip().upper()
            if Motocicleta.query.filter_by(placa=placa_limpia).first():
                flash(f'La placa {placa_limpia} ya está registrada.', 'warning')
                return render_template('registrar_moto.html', form=form, cliente=cliente)

            km_inicial = int(form.kilometraje_actual.data or 0)
            nueva_moto = Motocicleta(
                marca=(form.marca.data or '').strip(),
                modelo=(form.modelo.data or '').strip(),
                placa=placa_limpia,
                numero_motor='',
                cliente_id=cliente.id
            )
            db.session.add(nueva_moto)

            historial_inicial = HistorialKilometraje(
                motocicleta=nueva_moto,
                kilometraje=km_inicial,
                motivo='Registro inicial'
            )
            db.session.add(historial_inicial)

            db.session.commit()
            flash('Motocicleta registrada exitosamente', 'success')
            return redirect(url_for('panel_recepcionista'))
        except Exception as e:
            db.session.rollback()
            flash('Error al registrar la motocicleta: ' + str(e), 'danger')
    
    return render_template('registrar_moto.html', form=form, cliente=cliente)

@app.route('/listar_clientes')
@login_required
@roles_required('admin', 'recepcionista')
def listar_clientes():

    clientes = Cliente.query.all()

    return render_template(
        'listar_clientes.html',
        clientes=clientes,
        total_notificaciones=0,
        notificaciones=[]
    )

@app.route('/eliminar_cita/<int:cita_id>', methods=['POST'])
@login_required
@roles_required('admin', 'recepcionista')
def eliminar_cita(cita_id):
    try:
        cita = ReservaServicio.query.get_or_404(cita_id)
        db.session.delete(cita)
        db.session.commit()
        flash('Cita eliminada exitosamente', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error al eliminar la cita: {str(e)}', 'danger')
    
    return redirect(url_for('panel_recepcionista'))

@app.route('/crear_cita', methods=['GET', 'POST'])
@login_required
@roles_required('admin', 'recepcionista')
def crear_cita():
    form = CitaForm()
    clientes = Cliente.query.all()
    servicios = Servicio.query.filter_by(es_adicional=False).all()
    
    if request.method == 'POST':
        if form.validate_on_submit():
            try:
                cliente_id = request.form.get('cliente_id')
                motocicleta_id = form.motocicleta_id.data
                fecha = form.fecha.data
                hora = form.hora.data
                tipo_servicio = form.tipo_servicio.data
                mensaje = form.mensaje.data
                numero_motor = request.form.get('numero_motor')

                fecha_hora = datetime.strptime(f"{fecha} {hora}", "%Y-%m-%d %H:%M")
                cita_existente = ReservaServicio.query.filter(
                    ReservaServicio.fecha_hora == fecha_hora,
                    ReservaServicio.estado != 'Completado'
                ).first()
                
                if cita_existente:
                    flash('Ya existe una cita programada para esa fecha y hora. Por favor, elija otro horario.', 'danger')
                    return render_template('crear_cita.html', form=form, clientes=clientes, servicios=servicios)
                
                cliente = Cliente.query.get_or_404(cliente_id)
                motocicleta = Motocicleta.query.get_or_404(motocicleta_id)
                
                if numero_motor and numero_motor != motocicleta.numero_motor:
                    motocicleta.numero_motor = numero_motor
                
                nueva_reserva = ReservaServicio(
                    nombre_cliente=cliente.nombre,
                    email=cliente.email,
                    telefono=cliente.telefono,
                    fecha_hora=fecha_hora,
                    mensaje=mensaje,
                    tipo_servicio=tipo_servicio,
                    motocicleta_id=motocicleta.id,
                    cliente_id=cliente.id,
                    estado='Pendiente'
                )
                
                db.session.add(nueva_reserva)
                db.session.commit()
                
                flash('Cita creada exitosamente', 'success')
                return redirect(url_for('panel_recepcionista'))
                
            except Exception as e:
                db.session.rollback()
                flash('Error al crear la cita: ' + str(e), 'danger')
    
    return render_template('crear_cita.html', form=form, clientes=clientes, servicios=servicios)

@app.route('/citas_pendientes')
@login_required
@roles_required('admin')
def citas_pendientes():

    citas = ReservaServicio.query.filter_by(
        estado='Pendiente'
    ).order_by(
        ReservaServicio.fecha_hora.asc()
    ).all()

    return render_template(
        'citas_pendientes.html',
        citas=citas
    )

@app.route('/agendar_cita_publica', methods=['GET', 'POST'])
def agendar_cita_publica():
    form = CitaPublicaForm()
    servicios = Servicio.query.filter_by(es_adicional=False).all()
    
    if request.method == 'POST':
        if form.validate_on_submit():
            try:
                cliente = Cliente.query.filter_by(email=form.email.data).first()
                if not cliente:
                    cliente = Cliente(
                        nombre=form.nombre.data,
                        email=form.email.data,
                        telefono=form.telefono.data
                    )
                    db.session.add(cliente)
                    db.session.flush()

                moto = Motocicleta.query.filter_by(placa=form.placa.data).first()
                if not moto:
                    moto = Motocicleta(
                        marca=form.marca_moto.data,
                        modelo=form.modelo_moto.data,
                        placa=form.placa.data,
                        numero_motor=(form.numero_motor.data if hasattr(form, 'numero_motor') and form.numero_motor.data else ''),
                        cliente_id=cliente.id
                    )
                    db.session.add(moto)
                    db.session.flush()

                fecha_hora = datetime.strptime(f"{form.fecha.data} {form.hora.data}", "%Y-%m-%d %H:%M")
                
                cita_existente = ReservaServicio.query.filter(
                    ReservaServicio.fecha_hora == fecha_hora,
                    ReservaServicio.estado != 'Completado'
                ).first()
                
                if cita_existente:
                    flash('Ya existe una cita programada para esa fecha y hora. Por favor, elija otro horario.', 'danger')
                    return render_template('agendar_cita_publica.html', form=form, servicios=servicios)
                
                nueva_reserva = ReservaServicio(
                    nombre_cliente=form.nombre.data,
                    email=form.email.data,
                    telefono=form.telefono.data,
                    fecha_hora=fecha_hora,
                    mensaje=form.mensaje.data,
                    tipo_servicio=form.tipo_servicio.data,
                    motocicleta_id=moto.id,
                    cliente_id=cliente.id,
                    estado='Pendiente'
                )
                
                db.session.add(nueva_reserva)
                db.session.commit()
                
                flash('Cita agendada exitosamente', 'success')
                return redirect(url_for('confirmacion_cita', reserva_id=nueva_reserva.id))
                
            except Exception as e:
                db.session.rollback()
                flash('Error al agendar la cita: ' + str(e), 'danger')
    
    return render_template('agendar_cita_publica.html', form=form, servicios=servicios)

@app.route('/confirmacion_cita/<int:reserva_id>')
def confirmacion_cita(reserva_id):
    reserva = ReservaServicio.query.get_or_404(reserva_id)

    return render_template(
        'confirmacion_cita.html',
        reserva=reserva
    )


@app.route('/buscar_cliente_documento')
@login_required
@roles_required('admin', 'recepcionista')
def buscar_cliente_documento():
    tipo = request.args.get('tipo_documento', '').strip()
    numero = request.args.get('numero_documento', '').strip()

    if not tipo or not numero:
        return jsonify({'encontrado': False}), 400

    cliente = Cliente.query.filter_by(
        tipo_documento=tipo,
        numero_documento=numero
    ).first()

    if not cliente:
        return jsonify({'encontrado': False})

    motocicletas = Motocicleta.query.filter_by(
        cliente_id=cliente.id
    ).all()

    return jsonify({
        'encontrado': True,
        'cliente': {
            'id': cliente.id,
            'nombre': cliente.nombre
        },
        'motocicletas': [{
            'id': moto.id,
            'marca': moto.marca,
            'modelo': moto.modelo,
            'placa': moto.placa
        } for moto in motocicletas]
    })
@app.route('/get_motocicletas/<int:cliente_id>')
@login_required
@roles_required('admin', 'recepcionista')
def get_motocicletas(cliente_id):
    cliente = Cliente.query.get_or_404(cliente_id)
    motocicletas = Motocicleta.query.filter_by(cliente_id=cliente_id).all()

    return jsonify({
        'tipo_documento': cliente.tipo_documento,
        'numero_documento': cliente.numero_documento,
        'motocicletas': [{
            'id': moto.id,
            'marca': moto.marca,
            'modelo': moto.modelo,
            'placa': moto.placa
        } for moto in motocicletas]
    })

@app.route('/editar_orden_trabajo/<int:orden_id>', methods=['GET', 'POST'])
@login_required
@roles_required('admin', 'recepcionista', 'mecanico')
def editar_orden_trabajo(orden_id):

    orden = OrdenTrabajo.query.options(
        joinedload(OrdenTrabajo.servicios_adicionales),
        joinedload(OrdenTrabajo.repuestos).joinedload(
            RepuestoOrdenTrabajo.repuesto
        )
    ).get_or_404(orden_id)

    # El mecanico solo puede acceder a sus propias ordenes.
    if (
        current_user.rol == 'mecanico'
        and orden.mecanico_id != current_user.id
    ):
        return jsonify({
            'error': 'No tienes permiso para modificar esta orden.'
        }), 403

    if request.method == 'POST':
        try:

            if orden.estado in (
                'Finalizada',
                'Finalizado sin servicios',
                'Completado'
            ):
                return jsonify({
                    'error': 'Esta orden ya fue finalizada y no puede modificarse.'
                }), 400

            if request.is_json:
                data = request.get_json()
            else:
                data = request.form

            # ==========================
            # ESTADO ANTERIOR
            # ==========================

            estado_anterior = orden.estado

            # Solo administracion y recepcion pueden cambiar
            # el mecanico asignado.
            if current_user.rol in ('admin', 'recepcionista'):
                orden.mecanico_id = data.get('mecanico_id')

            orden.diagnostico = data.get('diagnostico')
            nuevo_estado = data.get('estado')

            # ==========================
            # VALIDAR ESTADO
            # ==========================

            estados_permitidos = [
                'Pendiente',
                'En Proceso',
                'Finalizada',
                'Finalizado sin servicios',
                'Completado'
            ]

            if nuevo_estado not in estados_permitidos:
                return jsonify({
                    'error': 'Estado no válido'
                }), 400

            # ==========================
            # PROTEGER ORDEN FINALIZADA
            # ==========================

            if estado_anterior in [
                'Finalizada',
                'Finalizado sin servicios',
                'Completado'
            ] and nuevo_estado != estado_anterior:

                return jsonify({
                    'error': (
                        'Esta orden ya fue finalizada '
                        'y no puede volver a modificarse.'
                    )
                }), 400

            # ==========================
            # CAMBIO A COMPLETADO
            # ==========================

            if (
                nuevo_estado == 'Completado'
                and orden.estado != 'Completado'
            ):

                orden.fecha_fin = datetime.now(timezone.utc)

                if orden.reserva_servicio:
                    orden.reserva_servicio.estado = 'Completado'

            # ==========================
            # ACTUALIZAR ESTADO
            # ==========================

            orden.estado = nuevo_estado

            db.session.commit()

            # ==========================
            # NOTIFICAR CAMBIO DE ESTADO
            # ==========================

            if estado_anterior != nuevo_estado:

                administradores = Usuario.query.filter_by(
                    rol='admin'
                ).all()

                recepcionistas = Usuario.query.filter_by(
                    rol='recepcionista'
                ).all()

                cliente = 'Cliente'

                if orden.reserva_servicio:
                    cliente = orden.reserva_servicio.nombre_cliente

                for usuario in administradores + recepcionistas:

                    crear_notificacion(
                        usuario_id=usuario.id,
                        titulo='Estado de Orden Actualizado',
                        texto=(
                            f'La orden #{orden.id} de {cliente} '
                            f'cambió de "{estado_anterior}" '
                            f'a "{nuevo_estado}".'
                        ),
                        icono='tools',
                        url=url_for(
                            'editar_orden_trabajo',
                            orden_id=orden.id
                        )
                    )

            return jsonify({
                'message': 'Orden de trabajo actualizada correctamente'
            })

        except Exception as e:

            db.session.rollback()

            return jsonify({
                'error': str(e)
            }), 400

    # ==========================
    # DATOS PARA EL FORMULARIO
    # ==========================

    mecanicos = Usuario.query.filter_by(
        rol='mecanico'
    ).all()

    servicios = Servicio.query.all()

    return render_template(
        'editar_orden_trabajo.html',
        orden=orden,
        mecanicos=mecanicos,
        servicios=servicios
    )    

@app.route('/agregar_servicio_adicional/<int:orden_id>', methods=['POST'])
@login_required
@roles_required('admin', 'recepcionista', 'mecanico')
def agregar_servicio_adicional(orden_id):
    try:
        data = request.get_json()
        servicio_id = data.get('servicio_id')
        
        if not servicio_id:
            return jsonify({'error': 'ID de servicio no proporcionado'}), 400
        
        orden = OrdenTrabajo.query.options(
            db.joinedload(OrdenTrabajo.repuestos).joinedload(RepuestoOrdenTrabajo.repuesto)
        ).get_or_404(orden_id)
        servicio = Servicio.query.get_or_404(servicio_id)
        if (
            current_user.rol == 'mecanico'
            and orden.mecanico_id != current_user.id
        ):
            return jsonify({
                'error': 'No tienes permiso para modificar esta orden.'
            }), 403

        if orden.estado in (
            'Finalizada',
            'Finalizado sin servicios',
            'Completado'
        ):
            return jsonify({
                'error': 'No se pueden modificar servicios de una orden finalizada.'
            }), 400

        
        if servicio in orden.servicios_adicionales:
            return jsonify({'error': 'Este servicio ya está agregado a la orden'}), 400
        
        orden.servicios_adicionales.append(servicio)
        db.session.add(orden)
        db.session.flush()
        db.session.refresh(orden)
        db.session.commit()

        return jsonify({
            'message': 'Servicio adicional agregado exitosamente',
            'servicio': {
                'id': servicio.id,
                'nombre': servicio.nombre,
                'precio': float(servicio.precio)
            }
        })

    except Exception as e:
        db.session.rollback()
        app.logger.exception("Error al actualizar usuario %s", usuario_id)
        return jsonify({'error': str(e) or 'Error al actualizar el usuario.'}), 500

@app.route('/eliminar_servicio_adicional/<int:orden_id>/<int:servicio_id>', methods=['POST'])
@login_required
@roles_required('admin', 'recepcionista', 'mecanico')
def eliminar_servicio_adicional(orden_id, servicio_id):
    try:
        orden = OrdenTrabajo.query.get_or_404(orden_id)
        servicio = Servicio.query.get_or_404(servicio_id)
        if (
            current_user.rol == 'mecanico'
            and orden.mecanico_id != current_user.id
        ):
            return jsonify({
                'error': 'No tienes permiso para modificar esta orden.'
            }), 403

        if orden.estado in (
            'Finalizada',
            'Finalizado sin servicios',
            'Completado'
        ):
            return jsonify({
                'error': 'No se pueden modificar servicios de una orden finalizada.'
            }), 400

        
        if servicio not in orden.servicios_adicionales:
            return jsonify({'error': 'Este servicio no está en la orden'}), 400
        
        orden.servicios_adicionales.remove(servicio)
        db.session.commit()
        return jsonify({'message': 'Servicio eliminado correctamente'})

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 400

@app.route('/servicio/<string:tipo>')
def ver_servicio(tipo):
    servicios_info = {
        'mantenimiento': {
            'titulo': 'Mantenimiento Preventivo',
            'descripcion': 'Nuestro servicio de mantenimiento preventivo incluye:',
            'caracteristicas': [
                'Cambio de aceite y filtros',
                'Revisión y ajuste de frenos',
                'Revisión del sistema eléctrico',
                'Revisión de suspensión',
                'Diagnóstico computarizado',
                'Limpieza y ajuste de carburador'
            ],
            'precio': '50.000',
            'tiempo_estimado': '2-3 horas',
            'garantia': '3 meses'
        },
        'cda': {
            'titulo': 'Alistamiento para CDA',
            'descripcion': 'Preparamos tu moto para la revisión técnico-mecánica:',
            'caracteristicas': [
                'Revisión completa del sistema de frenos',
                'Verificación de luces y sistema eléctrico',
                'Control de emisiones',
                'Revisión de suspensión y dirección',
                'Verificación de documentación',
                'Ajustes necesarios para aprobar la revisión'
            ],
            'precio': '80.000',
            'tiempo_estimado': '3-4 horas',
            'garantia': '1 mes'
        },
        'electrico': {
            'titulo': 'Reparaciones Eléctricas',
            'descripcion': 'Servicio completo de sistema eléctrico:',
            'caracteristicas': [
                'Diagnóstico del sistema eléctrico',
                'Reparación de arranque y alternador',
                'Instalación de accesorios eléctricos',
                'Reparación de cortocircuitos',
                'Cambio de baterí­a',
                'Actualización de sistema de luces'
            ],
            'precio': '100.000',
            'tiempo_estimado': '2-5 horas',
            'garantia': '6 meses'
        }
    }
    
    if tipo not in servicios_info:
        flash('Servicio no encontrado', 'danger')
        return redirect(url_for('index'))
        
    return render_template('detalle_servicio.html', servicio=servicios_info[tipo])

@app.route('/agregar_usuario', methods=['POST'])
@login_required
@roles_required('admin')
def agregar_usuario():
    try:
        nombre_usuario = request.form.get('nombre_usuario')
        clave = request.form.get('clave')
        rol = request.form.get('rol')

        if not all([nombre_usuario, clave, rol]):
            return jsonify({'error': 'Todos los campos son requeridos'}), 400

        usuario_existente = Usuario.query.filter_by(nombre_usuario=nombre_usuario).first()
        if usuario_existente:
            return jsonify({'error': 'El nombre de usuario ya está en uso'}), 400

        nuevo_usuario = Usuario(
            nombre_usuario=nombre_usuario,
            rol=rol
        )
        nuevo_usuario.set_password(clave)

        db.session.add(nuevo_usuario)
        db.session.commit()

        return jsonify({'message': 'Usuario agregado exitosamente'}), 200

    except Exception as e:
        db.session.rollback()
        app.logger.exception('Error al actualizar usuario %s', usuario_id)
        return jsonify({'error': str(e) or 'Error al actualizar el usuario.'}), 500

        

@app.route('/usuarios/editar/<int:usuario_id>', methods=['GET', 'POST'])
@login_required
@roles_required('admin')
def editar_usuario(usuario_id):
    usuario = Usuario.query.get_or_404(usuario_id)

    if request.method == 'GET':
        return render_template('editar_usuario.html', usuario=usuario)

    try:
        nombre_usuario = request.form.get('nombre_usuario', '').strip()
        nombre_completo = request.form.get('nombre_completo', '').strip()
        clave = request.form.get('clave', '').strip()
        rol = request.form.get('rol', '').strip()

        if not nombre_usuario or rol not in ['admin', 'recepcionista', 'mecanico', 'cliente']:
            return jsonify({'error': 'Verifica el nombre y el rol.'}), 400

        existente = Usuario.query.filter(
            Usuario.nombre_usuario == nombre_usuario,
            Usuario.id != usuario_id
        ).first()

        if existente:
            return jsonify({'error': 'Ese nombre de usuario ya existe.'}), 400

        usuario.nombre_usuario = nombre_usuario
        usuario.nombre_completo = nombre_completo
        usuario.rol = rol

        if clave:
            usuario.set_password(clave)

        db.session.commit()
        return jsonify({'message': 'Usuario actualizado correctamente.'})

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@app.route('/usuarios/eliminar/<int:id>')
@login_required
@roles_required('admin')
def eliminar_usuario(id):
    usuario = Usuario.query.get_or_404(id)

    if usuario.nombre_usuario == 'admin':
        flash('No se puede eliminar el usuario administrador.', 'danger')
        return redirect(url_for('admin_panel'))

    administrador = Usuario.query.filter(
        Usuario.rol == 'admin',
        Usuario.id != usuario.id
    ).first()

    if not administrador:
        flash('No existe otro administrador para conservar los registros.', 'danger')
        return redirect(url_for('admin_panel'))

    try:
        nombre_historico = usuario.nombre_completo or usuario.nombre_usuario

        # Conservar el nombre del mecanico en las ordenes
        OrdenTrabajo.query.filter_by(
            mecanico_id=usuario.id
        ).update(
            {OrdenTrabajo.mecanico_nombre_historico: nombre_historico},
            synchronize_session=False
        )

        # Conservar los movimientos y reasignarlos al administrador
        MovimientoRepuesto.query.filter_by(
            usuario_id=usuario.id
        ).update(
            {
                MovimientoRepuesto.usuario_nombre_historico: nombre_historico,
                MovimientoRepuesto.usuario_id: administrador.id
            },
            synchronize_session=False
        )

        # Conservar las notificaciones
        Notificacion.query.filter_by(
            usuario_id=usuario.id
        ).update(
            {Notificacion.usuario_id: administrador.id},
            synchronize_session=False
        )

        db.session.delete(usuario)
        db.session.commit()

        flash('Usuario eliminado correctamente. Se conservaron sus registros historicos.', 'success')

    except Exception as e:
        db.session.rollback()
        flash(f'No se pudo eliminar el usuario: {str(e)}', 'danger')

    return redirect(url_for('admin_panel'))

@app.route('/editar_cliente/<int:cliente_id>', methods=['GET', 'POST'])
@login_required
@roles_required('admin', 'recepcionista')
def editar_cliente(cliente_id):

    cliente = Cliente.query.get_or_404(cliente_id)
    
    if request.method == 'POST':
        try:
            data = request.get_json()
            cliente.nombre = data['nombre']
            cliente.email = data['email']
            cliente.telefono = data['telefono']
            
            motos_enviadas = data.get('motocicletas') or []
            ids_mantenidos = {m.get('id') for m in motos_enviadas if m.get('id')}

            with db.session.no_autoflush:
                for moto_actual in list(cliente.motocicletas):
                    if moto_actual.id not in ids_mantenidos:
                        HistorialKilometraje.query.filter_by(motocicleta_id=moto_actual.id).delete(synchronize_session=False)
                        db.session.delete(moto_actual)

            for moto_data in motos_enviadas:
                placa_limpia = (moto_data.get('placa') or '').strip().upper()
                if not placa_limpia:
                    db.session.rollback()
                    return jsonify({'status': 'error', 'message': 'La placa de la motocicleta es obligatoria.'})

                if moto_data.get('id'):
                    moto = Motocicleta.query.filter_by(id=moto_data['id'], cliente_id=cliente.id).first()
                    if moto:
                        duplicada = Motocicleta.query.filter(
                            Motocicleta.placa == placa_limpia,
                            Motocicleta.id != moto.id
                        ).first()
                        if duplicada:
                            db.session.rollback()
                            return jsonify({'status': 'error', 'message': f'La placa {placa_limpia} ya está registrada.'})

                        moto.marca = (moto_data.get('marca') or '').strip()
                        moto.modelo = (moto_data.get('modelo') or '').strip()
                        moto.placa = placa_limpia
                        moto.numero_motor = (moto_data.get('numero_motor') or '').strip()
                else:
                    if Motocicleta.query.filter_by(placa=placa_limpia).first():
                        db.session.rollback()
                        return jsonify({'status': 'error', 'message': f'La placa {placa_limpia} ya está registrada.'})

                    nueva_moto = Motocicleta(
                        marca=(moto_data.get('marca') or '').strip(),
                        modelo=(moto_data.get('modelo') or '').strip(),
                        placa=placa_limpia,
                        numero_motor=(moto_data.get('numero_motor') or '').strip(),
                        cliente_id=cliente.id
                    )
                    db.session.add(nueva_moto)

                    historial_inicial = HistorialKilometraje(
                        motocicleta=nueva_moto,
                        kilometraje=0,
                        motivo='Registro inicial'
                    )
                    db.session.add(historial_inicial)

            db.session.commit()
            return jsonify({'status': 'success'})
            
        except Exception as e:
            db.session.rollback()
            return jsonify({'status': 'error', 'message': str(e)})
    
    return render_template('editar_cliente.html', cliente=cliente)

@app.route('/repuestos')
@login_required
@roles_required('admin', 'recepcionista')
def listar_repuestos():

    repuestos = Repuesto.query.order_by(Repuesto.nombre).all()

    return render_template(
        'repuestos/listar_repuestos.html',
        repuestos=repuestos,
        total_notificaciones=0,
        notificaciones=[]
    )

@app.route('/repuestos/crear', methods=['GET', 'POST'])
@login_required
@roles_required('admin', 'recepcionista')
def crear_repuesto():
    form = RepuestoForm()
    if form.validate_on_submit():
        try:
            nuevo_repuesto = Repuesto(
                codigo=form.codigo.data.strip().upper(),
                nombre=form.nombre.data.strip(),
                descripcion=form.descripcion.data.strip() if form.descripcion.data else None,
                precio=float(form.precio.data.replace(',', '')),
                stock=int(form.stock.data)
            )
            db.session.add(nuevo_repuesto)
            db.session.commit()
            flash('Repuesto creado exitosamente', 'success')
            return redirect(url_for('listar_repuestos'))
        except Exception as e:
            db.session.rollback()
            flash(f'Error al crear el repuesto: {str(e)}', 'danger')
    
    return render_template('repuestos/crear_repuesto.html', form=form)

@app.route('/repuestos/editar/<int:repuesto_id>', methods=['GET', 'POST'])
@login_required
@roles_required('admin', 'recepcionista')
def editar_repuesto(repuesto_id):
    repuesto = Repuesto.query.get_or_404(repuesto_id)
    form = RepuestoForm(obj=repuesto)
    stock_anterior = int(repuesto.stock or 0)

    if form.validate_on_submit():
        try:
            precio_raw = str(form.precio.data if form.precio.data is not None else '0').replace(',', '').strip()
            precio_decimal = Decimal(precio_raw).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
            if precio_decimal < Decimal('0.00'):
                flash('El precio no puede ser negativo.', 'danger')
                return render_template('repuestos/editar_repuesto.html', form=form, repuesto=repuesto)

            nuevo_stock = int(form.stock.data)
            if nuevo_stock < 0:
                flash('El stock no puede ser negativo.', 'danger')
                return render_template('repuestos/editar_repuesto.html', form=form, repuesto=repuesto)

            repuesto.codigo = form.codigo.data.strip().upper()
            repuesto.nombre = form.nombre.data.strip()
            repuesto.descripcion = form.descripcion.data.strip() if form.descripcion.data else None
            repuesto.precio = precio_decimal
            repuesto.stock = nuevo_stock
            repuesto.stock_minimo = int(form.stock_minimo.data)
            repuesto.fecha_actualizacion = datetime.now(timezone.utc)

            diferencia = nuevo_stock - stock_anterior
            if diferencia != 0:
                tipo_mov = 'Entrada' if diferencia > 0 else 'Salida'
                movimiento = MovimientoRepuesto(
                    repuesto_id=repuesto.id,
                    tipo_movimiento=tipo_mov,
                    cantidad=abs(diferencia),
                    motivo=f'Ajuste desde edicion de repuesto {repuesto.codigo}',
                    usuario_id=current_user.id
                )
                db.session.add(movimiento)

            db.session.commit()
            flash('Repuesto actualizado exitosamente', 'success')
            return redirect(url_for('listar_repuestos'))
        except Exception as e:
            db.session.rollback()
            flash(f'Error al actualizar el repuesto: {str(e)}', 'danger')

    return render_template('repuestos/editar_repuesto.html', form=form, repuesto=repuesto)

# ==========================================
# RUTAS DE ELIMINACIÓN DE REPUESTOS (CORREGIDAS)
# ==========================================

@app.route('/eliminar_repuesto/<int:solicitud_id>', methods=['POST'])
@login_required
@roles_required('admin', 'recepcionista', 'mecanico') # <--- Cambiado para dar soporte a todos los roles
def eliminar_repuesto(solicitud_id):
    solicitud = RepuestoOrdenTrabajo.query.get_or_404(solicitud_id)

    if solicitud.orden_trabajo.estado in ('Finalizada', 'Finalizado sin servicios', 'Completado'):
        flash('No se pueden eliminar repuestos de una orden finalizada.', 'warning')
        return redirect(url_for('ver_orden_trabajo', orden_id=solicitud.orden_trabajo_id))
    
    # Si el usuario actual es un técnico, aplicamos restricciones de seguridad lógica
    if current_user.rol.lower() == 'mecanico':
        if solicitud.estado != 'Solicitado':
            flash('Solo puedes eliminar solicitudes de repuestos que estén pendientes ("Solicitado").', 'warning')
            return redirect(request.referrer or url_for('panel_mecanico'))
        
        if solicitud.orden_trabajo.mecanico_id != current_user.id:
            flash('No tienes permiso para eliminar repuestos de esta orden de trabajo.', 'danger')
            return redirect(request.referrer or url_for('panel_mecanico'))
            
    try:
        db.session.delete(solicitud)
        db.session.commit()
        flash('Solicitud de repuesto eliminada correctamente', 'success')
    except Exception as e:
        db.session.rollback()
        flash('Ocurrió un error al eliminar la solicitud', 'error')

    return redirect(request.referrer or url_for('panel_recepcionista'))

@app.route('/eliminar_repuesto_catalogo/<int:repuesto_id>', methods=['POST'])
@login_required
@roles_required('admin', 'recepcionista')
def eliminar_repuesto_catalogo(repuesto_id):
    repuesto = Repuesto.query.get_or_404(repuesto_id)

    if MovimientoRepuesto.query.filter_by(repuesto_id=repuesto.id).first():
        flash('No se puede eliminar el repuesto porque tiene movimientos de inventario registrados.', 'warning')
        return redirect(url_for('catalogo_precios'))

    try:
        db.session.delete(repuesto)
        db.session.commit()
        flash('Repuesto eliminado correctamente.', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error al eliminar el repuesto: {str(e)}', 'danger')

    return redirect(url_for('catalogo_precios'))

@app.route('/eliminar_solicitud_repuesto/<int:solicitud_id>', methods=['POST'])
@login_required
@roles_required('admin', 'recepcionista', 'mecanico') # <--- Cambiado para dar soporte a todos los roles
def eliminar_solicitud_repuesto(solicitud_id):
    solicitud = RepuestoOrdenTrabajo.query.get_or_404(solicitud_id)

    if solicitud.orden_trabajo.estado in ('Finalizada', 'Finalizado sin servicios', 'Completado'):
        flash('No se pueden eliminar repuestos de una orden finalizada.', 'warning')
        return redirect(url_for('ver_orden_trabajo', orden_id=solicitud.orden_trabajo_id))

    # Si el usuario actual es un técnico, aplicamos restricciones de seguridad lógica
    if current_user.rol.lower() == 'mecanico':
        if solicitud.estado != 'Solicitado':
            flash('Solo se pueden eliminar solicitudes pendientes.', 'warning')
            return redirect(url_for('ver_orden_trabajo', orden_id=solicitud.orden_trabajo_id))

        if solicitud.orden_trabajo.mecanico_id != current_user.id:
            flash('No tienes permiso para eliminar esta solicitud.', 'danger')
            return redirect(url_for('panel_mecanico'))

    try:
        db.session.delete(solicitud)
        db.session.commit()
        flash('Solicitud eliminada correctamente.', 'success')
    except Exception as e:
        db.session.rollback()
        flash('Ocurrió un error al eliminar la solicitud', 'danger')

    return redirect(request.referrer or url_for('panel_recepcionista'))

# ==========================================

@app.route('/motocicletas')
@login_required
@roles_required('admin', 'recepcionista')
def listar_motocicletas():
    placa = request.args.get('placa', '')
    cliente = request.args.get('cliente', '')

    query = Motocicleta.query.join(Cliente)

    if placa:
        query = query.filter(
            Motocicleta.placa.ilike(f'%{placa}%')
        )

    if cliente:
        query = query.filter(
            Cliente.nombre.ilike(f'%{cliente}%')
        )

    motocicletas = query.order_by(
        Cliente.nombre,
        Motocicleta.placa
    ).all()

    # ==========================
    # RECOMENDACIONES
    # ==========================

    recomendaciones = {}
    recomendaciones_servicio = {}

    for moto in motocicletas:

        recomendaciones[moto.id] = (
            obtener_recomendacion_mantenimiento(moto)
        )

        recomendaciones_servicio[moto.id] = (
            obtener_recomendaciones_servicio(moto)
        )

    # ==========================
    # MOSTRAR MOTOCICLETAS
    # ==========================

    return render_template(
        'motocicletas/listar_motocicletas.html',
        motocicletas=motocicletas,
        recomendaciones=recomendaciones,
        recomendaciones_servicio=recomendaciones_servicio,
        total_notificaciones=0,
        notificaciones=[]
    )
@app.route('/recordatorio_whatsapp/<int:moto_id>')
@login_required
@roles_required('admin', 'recepcionista')
def recordatorio_whatsapp(moto_id):

    moto = Motocicleta.query.get_or_404(moto_id)

    estado_mantenimiento = calcular_estado_mantenimiento(moto)

    if not moto.cliente:
        flash(
            'La motocicleta no tiene un cliente asociado.',
            'danger'
        )
        return redirect(url_for('listar_motocicletas'))

    telefono = moto.cliente.telefono

    if not telefono:
        flash(
            'El cliente no tiene un número de teléfono registrado.',
            'warning'
        )
        return redirect(url_for('listar_motocicletas'))

    # ==========================
    # OBTENER RECOMENDACIONES
    # ==========================

    recomendacion = obtener_recomendacion_mantenimiento(moto)

    revisiones = obtener_recomendaciones_servicio(moto)

    # ==========================
    # CONSTRUIR MENSAJE
    # ==========================

    recomendaciones_texto = '\n'.join(
    f'{i}. {revision}'
    for i, revision in enumerate(revisiones, start=1)
)

    mensaje = (
    f'Hola {moto.cliente.nombre}, te contactamos de Familia Motera.\n\n'
    f'Motocicleta: {moto.marca} {moto.modelo}\n'
    f'Placa: {moto.placa}\n'
    f'Kilometraje actual: {moto.kilometraje_actual:,} km\n'
    f'Ultimo mantenimiento: '
    f'{moto.kilometraje_ultimo_mantenimiento:,} km\n\n'
    f'{recomendacion["mensaje"]}\n\n'
    f'Recomendamos revisar:\n\n'
    f'{recomendaciones_texto}\n\n'
    f'Puedes comunicarte con nosotros para programar '
    f'tu mantenimiento preventivo.'
)

    # ==========================
    # PREPARAR WHATSAPP
    # ==========================

    print("========== MENSAJE REAL ==========")
    print(repr(mensaje))
    print("==================================")

    import urllib.parse

    telefono_limpio = ''.join(
        caracter
        for caracter in telefono
        if caracter.isdigit()
    )

    parametros = urllib.parse.urlencode({
        'text': mensaje
    })

    url_whatsapp = (
        f'https://wa.me/57{telefono_limpio}'
        f'?{parametros}'
    )

    return redirect(url_whatsapp)

@app.route('/motocicletas/editar/<int:moto_id>', methods=['GET', 'POST'])
@login_required
@roles_required('admin', 'recepcionista')
def editar_motocicleta(moto_id):
    moto = Motocicleta.query.get_or_404(moto_id)
    form = MotoForm(obj=moto)
    
    if form.validate_on_submit():
        try:
            moto.marca = form.marca.data
            moto.modelo = form.modelo.data
            moto.placa = form.placa.data
            moto.numero_motor = form.numero_motor.data
            moto.kilometraje_actual = form.kilometraje_actual.data
            
            db.session.commit()
            flash('Motocicleta actualizada exitosamente', 'success')
            return redirect(url_for('listar_motocicletas'))
        except Exception as e:
            db.session.rollback()
            flash(f'Error al actualizar la motocicleta: {str(e)}', 'danger')
    
    return render_template('motocicletas/editar_motocicleta.html', form=form, moto=moto)

@app.route('/motocicletas/<int:moto_id>/historial')
@login_required
@roles_required('admin', 'recepcionista')
def historial_motocicleta(moto_id):

    moto = Motocicleta.query.get_or_404(moto_id)

    reservas = ReservaServicio.query.filter_by(
        motocicleta_id=moto_id
    ).order_by(
        ReservaServicio.fecha_hora.desc()
    ).all()

    ordenes_trabajo = OrdenTrabajo.query.join(
        ReservaServicio
    ).filter(
        ReservaServicio.motocicleta_id == moto_id
    ).order_by(
        OrdenTrabajo.fecha_inicio.desc()
    ).all()

    facturas = Factura.query.join(
        OrdenTrabajo
    ).join(
        ReservaServicio
    ).filter(
        ReservaServicio.motocicleta_id == moto_id
    ).all()

    total_gastado = sum(f.total for f in facturas)

    historial_kilometraje = HistorialKilometraje.query.filter_by(
        motocicleta_id=moto_id
    ).order_by(
        HistorialKilometraje.fecha_registro.desc()
    ).all()

    historial_mantenimientos = HistorialMantenimiento.query.filter_by(
        motocicleta_id=moto_id
    ).order_by(
        HistorialMantenimiento.fecha.desc()
    ).all()

    total_visitas = len(ordenes_trabajo)

    ultima_visita = None

    if ordenes_trabajo:
        ultima_visita = ordenes_trabajo[0].fecha_inicio

    # ==============================
    # ESTADO DEL MANTENIMIENTO
    # ==============================

    estado_mantenimiento = calcular_estado_mantenimiento(moto)

    return render_template(
        'motocicletas/historial_motocicleta.html',
        moto=moto,
        historial_kilometraje=historial_kilometraje,
        historial_mantenimientos=historial_mantenimientos,
        reservas=reservas,
        ordenes_trabajo=ordenes_trabajo,
        facturas=facturas,
        total_gastado=total_gastado,
        total_visitas=total_visitas,
        ultima_visita=ultima_visita,
        estado_mantenimiento=estado_mantenimiento
    )

@app.route('/motocicletas/<int:moto_id>/kilometraje', methods=['GET', 'POST'])
@login_required
@roles_required('admin', 'recepcionista')
def registrar_kilometraje(moto_id):

    moto = Motocicleta.query.get_or_404(moto_id)
    form = KilometrajeForm()

    if form.validate_on_submit():
        try:
            nuevo_kilometraje = form.kilometraje.data

            if nuevo_kilometraje < moto.kilometraje_actual:
                flash(
                    f'El kilometraje no puede ser menor al actual '
                    f'({moto.kilometraje_actual} km).',
                    'danger'
                )
                return render_template(
                    'motocicletas/registrar_kilometraje.html',
                    form=form,
                    moto=moto
                )

            historial = HistorialKilometraje(
                motocicleta_id=moto.id,
                kilometraje=nuevo_kilometraje,
                motivo=form.motivo.data
            )

            moto.kilometraje_actual = nuevo_kilometraje

            db.session.add(historial)
            db.session.commit()

            flash('Kilometraje registrado exitosamente.', 'success')

            return redirect(
                url_for('historial_motocicleta', moto_id=moto.id)
            )

        except Exception as e:
            db.session.rollback()
            flash(
                f'Error al registrar el kilometraje: {str(e)}',
                'danger'
            )

    return render_template(
        'motocicletas/registrar_kilometraje.html',
        form=form,
        moto=moto
    )

@app.route('/servicios')
@login_required
@roles_required('admin', 'recepcionista')
def listar_servicios():
    servicios = Servicio.query.order_by(Servicio.nombre).all()
    return render_template('servicios/listar_servicios.html', servicios=servicios)

@app.route('/servicios/crear', methods=['GET', 'POST'])
@login_required
@roles_required('admin', 'recepcionista')
def crear_servicio():
    if request.method == 'POST':
        try:
            nuevo_servicio = Servicio(
                nombre=request.form['nombre'].strip(),
                codigo=request.form['codigo'].strip().upper(),
                descripcion=request.form['descripcion'].strip(),
                precio=float(request.form['precio'].replace(',', '')),
                es_adicional=bool(request.form.get('es_adicional'))
            )
            db.session.add(nuevo_servicio)
            db.session.commit()
            flash('Servicio creado exitosamente', 'success')
            return redirect(url_for('listar_servicios'))
        except Exception as e:
            db.session.rollback()
            flash(f'Error al crear el servicio: {str(e)}', 'danger')
    
    return render_template('agregar_servicio.html')

@app.route('/servicios/editar/<int:servicio_id>', methods=['GET', 'POST'])
@login_required
@roles_required('admin', 'recepcionista')
def editar_servicio(servicio_id):
    servicio = Servicio.query.get_or_404(servicio_id)
    
    if request.method == 'POST':
        try:
            servicio.nombre = request.form['nombre'].strip()
            servicio.codigo = request.form['codigo'].strip().upper()
            servicio.descripcion = request.form['descripcion'].strip()
            servicio.precio = float(request.form['precio'].replace(',', ''))
            servicio.es_adicional = bool(request.form.get('es_adicional'))
            
            db.session.commit()
            flash('Servicio actualizado exitosamente', 'success')
            return redirect(url_for('listar_servicios'))
        except Exception as e:
            db.session.rollback()
            flash(f'Error al actualizar el servicio: {str(e)}', 'danger')
    
    return render_template('editar_servicio.html', servicio=servicio)

@app.route('/historial/cliente/<int:cliente_id>')
@login_required
@roles_required('admin', 'recepcionista')
def historial_cliente(cliente_id):
    cliente = Cliente.query.get_or_404(cliente_id)
    citas = ReservaServicio.query.filter_by(cliente_id=cliente_id).order_by(ReservaServicio.fecha_hora.desc()).all()
    
    ordenes_trabajo = OrdenTrabajo.query.join(ReservaServicio).filter(
        ReservaServicio.cliente_id == cliente_id
    ).order_by(OrdenTrabajo.fecha_inicio.desc()).all()
    
    facturas = Factura.query.join(OrdenTrabajo).join(ReservaServicio).filter(
        ReservaServicio.cliente_id == cliente_id
    ).order_by(Factura.fecha_emision.desc()).all()
    
    return render_template('historial/historial_cliente.html',
                         cliente=cliente,
                         citas=citas,
                         ordenes_trabajo=ordenes_trabajo,
                         facturas=facturas)

@app.route('/buscar/clientes')
@login_required
@roles_required('admin', 'recepcionista')
def buscar_clientes():
    termino = request.args.get('q', '')
    if termino:
        clientes = Cliente.query.filter(
            db.or_(
                Cliente.nombre.ilike(f'%{termino}%'),
                Cliente.email.ilike(f'%{termino}%'),
                Cliente.telefono.ilike(f'%{termino}%')
            )
        ).all()
    else:
        clientes = []
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return jsonify([{
            'id': c.id,
            'nombre': c.nombre,
            'email': c.email,
            'telefono': c.telefono
        } for c in clientes])
    
    return render_template('busqueda/buscar_clientes.html', clientes=clientes, termino=termino)

@app.route('/buscar/motos')
@login_required
@roles_required('admin', 'recepcionista')
def buscar_motos():
    placa = request.args.get('placa', '')
    if placa:
        motos = Motocicleta.query.join(Cliente).filter(
            Motocicleta.placa.ilike(f'%{placa}%')
        ).order_by(Motocicleta.placa).all()
    else:
        motos = []
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return jsonify([{
            'id': m.id,
            'placa': m.placa,
            'marca': m.marca,
            'modelo': m.modelo,
            'cliente': m.cliente.nombre
        } for m in motos])
    
    return render_template('busqueda/buscar_motos.html', motos=motos, placa=placa)

@app.route('/buscar/recibos_caja')
@login_required
@roles_required('admin', 'recepcionista')
def buscar_recibos_caja():
    numero = request.args.get('numero', '')
    if numero:
        facturas = Factura.query.filter(
            Factura.numero_factura.ilike(f'%{numero}%')
        ).order_by(Factura.fecha_emision.desc()).all()
    else:
        facturas = []
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return jsonify([{
            'id': f.id,
            'numero': f.numero_factura,
            'fecha': f.fecha_emision.strftime('%Y-%m-%d'),
            'total': float(f.total),
            'estado': f.estado
        } for f in facturas])
    
    return render_template('busqueda/buscar_recibos_caja.html', facturas=facturas, numero=numero)

@app.route('/mecanico/solicitar_repuesto/<int:orden_id>', methods=['GET', 'POST'])
@login_required
@roles_required('mecanico')
def solicitar_repuesto(orden_id):

    orden = OrdenTrabajo.query.get_or_404(orden_id)

    if orden.mecanico_id != current_user.id:
        flash('No tienes permisos para modificar esta orden', 'danger')
        return redirect(url_for('panel_mecanico'))

    if request.method == 'POST':
        try:
            repuesto_ids = request.form.getlist('repuesto_id[]')
            cantidades = request.form.getlist('cantidad[]')
            notas = request.form.get('notas', '').strip()

            if not repuesto_ids or len(repuesto_ids) != len(cantidades):
                raise ValueError('Agregue al menos un repuesto y su cantidad.')

            solicitudes = {}

            for repuesto_id, cantidad_texto in zip(repuesto_ids, cantidades):
                if not repuesto_id:
                    raise ValueError('Seleccione todos los repuestos.')

                cantidad = int(cantidad_texto)

                if cantidad < 1:
                    raise ValueError('La cantidad debe ser mayor que cero.')

                repuesto = Repuesto.query.get(int(repuesto_id))

                if not repuesto:
                    raise ValueError('Uno de los repuestos seleccionados no existe.')

                if repuesto.id in solicitudes:
                    raise ValueError('No repita el mismo repuesto. Selecci?nelo una sola vez e indique la cantidad total.')

                if repuesto.stock < cantidad:
                    raise ValueError(
                        f'No hay suficiente stock de {repuesto.nombre}. '
                        f'Disponible: {repuesto.stock}.'
                    )

                solicitudes[repuesto.id] = (repuesto, cantidad)

            for repuesto, cantidad in solicitudes.values():
                solicitud = RepuestoOrdenTrabajo(
                    orden_trabajo_id=orden.id,
                    repuesto_id=repuesto.id,
                    cantidad=cantidad,
                    notas=notas
                )
                db.session.add(solicitud)

            db.session.commit()

            detalle = ', '.join(
                f'{repuesto.nombre} (cantidad: {cantidad})'
                for repuesto, cantidad in solicitudes.values()
            )

            administradores = Usuario.query.filter_by(rol='admin').all()
            recepcionistas = Usuario.query.filter_by(rol='recepcionista').all()

            for usuario in administradores + recepcionistas:
                crear_notificacion(
                    usuario_id=usuario.id,
                    titulo="Solicitud de Repuestos",
                    texto=f"{orden.reserva_servicio.nombre_cliente} solicit?: {detalle}",
                    icono="boxes",
                    url=url_for(
                        "editar_orden_trabajo",
                        orden_id=orden.id
                    )
                )

            flash('Solicitud de repuestos enviada exitosamente.', 'success')
            return redirect(url_for('ver_orden_trabajo', orden_id=orden.id))

        except Exception as e:
            db.session.rollback()
            flash(f'Error al solicitar los repuestos: {str(e)}', 'danger')

    repuestos = Repuesto.query.order_by(Repuesto.nombre).all()

    return render_template(
        'mecanico/solicitar_repuesto.html',
        orden=orden,
        repuestos=repuestos
    )

@app.route('/mecanico/ver_orden/<int:orden_id>')
@login_required
@roles_required('mecanico', 'admin', 'recepcionista')
def ver_orden_trabajo(orden_id):

    orden = OrdenTrabajo.query.options(
        db.joinedload(
            OrdenTrabajo.repuestos
        ).joinedload(
            RepuestoOrdenTrabajo.repuesto
        )
    ).get_or_404(orden_id)

    # Los mecánicos solamente pueden ver sus propias órdenes
    if current_user.rol == 'mecanico':

        if orden.mecanico_id != current_user.id:

            flash(
                'No tienes permisos para ver esta orden',
                'danger'
            )

            return redirect(
                url_for('panel_mecanico')
            )

    return render_template(
        'mecanico/ver_orden.html',
        orden=orden
    )

@app.route('/catalogo_precios')
@login_required
@roles_required('admin', 'recepcionista')
def catalogo_precios():
    repuestos = db.session.query(Repuesto).order_by(Repuesto.nombre).all()

    filtro = request.args.get('filtro')

    if filtro == 'bajo':
        repuestos = [
            r for r in repuestos
            if r.stock > 0 and r.stock <= r.stock_minimo
        ]

    categorias = {
        'Motor': ['KIT-PIS', 'KIT-CIL', 'KIT-BIE', 'BAL-MOT', 'EJE-LEV', 'VAL-MOT', 'GUI-VAL',
                  'SEL-MOT', 'ANI-RIK', 'KIT-DIS', 'EMP-MOT', 'CAR-MOT', 'BOM-ACE'],
        'Transmisión': ['KIT-ARR', 'CAD-MOT', 'COR-TRA'],
        'Chasis y Carrocerí­a': ['CHA-MOT', 'MAN-MOT', 'DEP-GAS', 'ESC-MOT', 'LUC-MOT', 'CAR-REP'],
        'Mantenimiento': ['ACE-MOT', 'LIQ-REF', 'FIL-AIR', 'FIL-ACE', 'ADH-MOT', 'SEL-MOT', 'LIM-MOT']
    }

    repuestos_por_categoria = {}

    for repuesto in repuestos:
        categoria_encontrada = None

        for categoria, codigos in categorias.items():
            if repuesto.codigo in codigos:
                categoria_encontrada = categoria
                break

        if categoria_encontrada:
            repuestos_por_categoria.setdefault(categoria_encontrada, []).append(repuesto)
        else:
            repuestos_por_categoria.setdefault('Otros', []).append(repuesto)

    # ======== ESTADíSTICAS ========

    total_repuestos = len(repuestos)

    stock_bajo = sum(
        1 for r in repuestos
        if r.stock > 0 and r.stock <= r.stock_minimo
    )

    agotados = sum(
        1 for r in repuestos
        if r.stock == 0
    )

    return render_template(
        'repuestos/catalogo_precios.html',
        categorias=repuestos_por_categoria,
        total_repuestos=total_repuestos,
        stock_bajo=stock_bajo,
        agotados=agotados
    )

@app.route('/movimientos_inventario')
@login_required
@roles_required('admin', 'recepcionista')
def movimientos_inventario():

    movimientos = db.session.query(MovimientoRepuesto)\
        .join(Repuesto)\
        .join(Usuario)\
        .order_by(MovimientoRepuesto.fecha.desc())\
        .all()

    return render_template(
        'repuestos/movimientos_inventario.html',
        movimientos=movimientos
    )

@app.route('/ajustar_stock/<int:repuesto_id>', methods=['POST'])
@login_required
@roles_required('admin', 'recepcionista')
def ajustar_stock(repuesto_id):
    try:
        repuesto = Repuesto.query.get_or_404(repuesto_id)
        cantidad = int(request.form.get('cantidad', 0))
        tipo_movimiento = request.form.get('tipo_movimiento')
        motivo = request.form.get('motivo', '').strip()

        if not motivo:
            return jsonify({'success': False, 'message': 'El motivo es obligatorio'}), 400

        if tipo_movimiento not in ['entrada', 'salida']:
            return jsonify({'success': False, 'message': 'Tipo de movimiento inválido'}), 400

        if cantidad <= 0:
            return jsonify({'success': False, 'message': 'La cantidad debe ser mayor a 0'}), 400

        if tipo_movimiento == 'salida' and cantidad > repuesto.stock:
            return jsonify({
                'success': False, 
                'message': f'Stock insuficiente. Stock actual: {repuesto.stock}'
            }), 400

        if tipo_movimiento == 'entrada':
            repuesto.stock += cantidad
        else:
            repuesto.stock -= cantidad

        movimiento = MovimientoRepuesto(
            repuesto_id=repuesto.id,
            tipo_movimiento=tipo_movimiento,
            cantidad=cantidad,
            motivo=motivo,
            usuario_id=current_user.id
        )
        
        db.session.add(movimiento)
        repuesto.fecha_actualizacion = datetime.now(timezone.utc)
        db.session.commit()

        alerta = None
        if repuesto.stock <= repuesto.stock_minimo:
            alerta = f'¡Alerta! El stock está por debajo o igual al mínimo ({repuesto.stock_minimo})'

        return jsonify({
            'success': True,
            'message': 'Stock actualizado correctamente',
            'nuevo_stock': repuesto.stock,
            'alerta': alerta
        })

    except ValueError:
        return jsonify({'success': False, 'message': 'Error en los datos ingresados'}), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/importar_repuestos', methods=['POST'])
@login_required
@roles_required('admin', 'recepcionista')
def importar_repuestos():
    if 'archivo' not in request.files:
        flash('No se seleccionó ningún archivo', 'danger')
        return redirect(url_for('catalogo_precios'))
    
    archivo = request.files['archivo']
    if archivo.filename == '':
        flash('No se seleccionó ningún archivo', 'danger')
        return redirect(url_for('catalogo_precios'))
    
    if not archivo.filename.endswith(('.xlsx', '.xls', '.csv')):
        flash('Formato de archivo no válido. Use Excel o CSV', 'danger')
        return redirect(url_for('catalogo_precios'))
    
    try:
        flash('Funcionalidad de importación en desarrollo', 'info')
    except Exception as e:
        flash(f'Error al importar repuestos: {str(e)}', 'danger')
    
    return redirect(url_for('catalogo_precios'))

# === INICIO CAMBIOS FAMILIA MOTERA (6 REQUERIMIENTOS) ===
from decimal import Decimal, ROUND_HALF_UP
from datetime import timedelta
from urllib.parse import quote
from werkzeug.security import generate_password_hash

CAPACIDAD_SIMULTANEA_TALLER = 3
DIAS_MOTO_REPRESADA = 30
ADMIN_WHATSAPP_NUMERO = "573000000000"  # Reemplazar por el numero del administrador


def _fm_money(valor):
    return Decimal(str(valor or "0")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def _fm_cupo_disponible(inicio_dt, duracion_min=60, excluir_reserva_id=None):
    fin_dt = inicio_dt + timedelta(minutes=int(duracion_min or 60))
    query = ReservaServicio.query.filter(
        ReservaServicio.estado.in_(["pendiente", "confirmada", "reagendada"])
    )
    if excluir_reserva_id:
        query = query.filter(ReservaServicio.id != excluir_reserva_id)

    cruces = 0
    for c in query.all():
        c_inicio = getattr(c, "fecha_hora", None) or getattr(c, "fecha", None)
        if not c_inicio:
            continue
        c_fin = c_inicio + timedelta(minutes=int(getattr(c, "duracion_min", 60) or 60))
        if inicio_dt < c_fin and fin_dt > c_inicio:
            cruces += 1
    return cruces < CAPACIDAD_SIMULTANEA_TALLER


def _fm_links_whatsapp(orden):
    moto = getattr(orden, "motocicleta", None)
    cliente = getattr(moto, "cliente", None) if moto else None
    tel_raw = "".join(ch for ch in str(getattr(cliente, "telefono", "") or "") if ch.isdigit())
    if tel_raw and not tel_raw.startswith("57"):
        tel_raw = f"57{tel_raw}"

    detalles = []
    fecha_aceite = getattr(orden, "proximo_cambio_aceite_fecha", None)
    km_aceite = getattr(orden, "proximo_cambio_aceite_km", None)
    rep_sug = getattr(orden, "proxima_reparacion_sugerida", None)
    if fecha_aceite:
        detalles.append(f"cambio de aceite ({fecha_aceite.strftime('%d/%m/%Y')})")
    if km_aceite:
        detalles.append(f"cambio de aceite a los {km_aceite} km")
    if rep_sug:
        detalles.append(f"reparacion/revision: {rep_sug}")
    resumen = ", ".join(detalles) if detalles else "mantenimiento programado por criterio tecnico"

    nombre_cli = getattr(cliente, "nombre", "Cliente")
    placa_moto = getattr(moto, "placa", "N/A")
    msg_cli = (
        f"Hola {nombre_cli}, te escribimos de Familia Motera. "
        f"Tu motocicleta placa {placa_moto} tiene registrado: {resumen}."
    )
    msg_adm = (
        f"Recordatorio Familia Motera | Cliente: {nombre_cli} ({getattr(cliente, 'telefono', 'Sin tel')}) | "
        f"Moto: {placa_moto} | Pendiente: {resumen}"
    )
    return {
        "url_cliente": f"https://wa.me/{tel_raw}?text={quote(msg_cli)}" if tel_raw else "#",
        "url_admin": f"https://wa.me/{ADMIN_WHATSAPP_NUMERO}?text={quote(msg_adm)}"
    }


@app.route("/fm/orden/<int:orden_id>/criterio-tecnico", methods=["POST"])
@login_required
def fm_guardar_criterio_tecnico(orden_id):
    if getattr(current_user, "rol", None) not in ("mecanicos", "mecanico", "administrador"):
        abort(403)
    orden = OrdenTrabajo.query.get_or_404(orden_id)
    km_val = request.form.get("proximo_cambio_aceite_km", "").strip()
    fecha_val = request.form.get("proximo_cambio_aceite_fecha", "").strip()
    rep_val = request.form.get("proxima_reparacion_sugerida", "").strip()

    orden.proximo_cambio_aceite_km = int(km_val) if km_val else None
    orden.proximo_cambio_aceite_fecha = datetime.strptime(fecha_val, "%Y-%m-%d").date() if fecha_val else None
    orden.proxima_reparacion_sugerida = rep_val or None
    if hasattr(orden, "recordatorio_enviado"):
        orden.recordatorio_enviado = False

    db.session.commit()
    flash("Criterio tecnico guardado sin calculo automatico del sistema.", "success")
    return redirect(request.referrer or url_for("index"))


@app.route("/fm/citas/<int:cita_id>/gestionar", methods=["POST"])
@login_required
def fm_gestionar_cita(cita_id):
    rol_actual = str(getattr(current_user, "rol", "") or "").strip().lower()
    if rol_actual not in ("admin", "administrador", "recepcionista"):
        abort(403)
    cita = ReservaServicio.query.get_or_404(cita_id)
    accion = (request.form.get("accion") or "").strip().lower()
    campo_fecha = "fecha_hora" if hasattr(cita, "fecha_hora") else "fecha"
    fecha_actual = getattr(cita, campo_fecha)
    duracion = int(getattr(cita, "duracion_min", 60) or 60)

    if accion == "confirmar":
        if not _fm_cupo_disponible(fecha_actual, duracion, excluir_reserva_id=cita.id):
            flash("No hay agenda disponible en ese horario para confirmar.", "danger")
            return redirect(request.referrer or url_for("index"))
        cita.estado = "confirmada"
    elif accion == "reagendar":
        nueva_str = (request.form.get("nueva_fecha_hora") or "").strip()
        if not nueva_str:
            flash("Debes indicar la nueva fecha y hora.", "warning")
            return redirect(request.referrer or url_for("index"))
        nueva_dt = datetime.strptime(nueva_str, "%Y-%m-%dT%H:%M")
        if not _fm_cupo_disponible(nueva_dt, duracion, excluir_reserva_id=cita.id):
            flash("El horario elegido no tiene cupo disponible en la agenda.", "danger")
            return redirect(request.referrer or url_for("index"))
        setattr(cita, campo_fecha, nueva_dt)
        cita.estado = "reagendada"
    elif accion == "cancelar":
        cita.estado = "cancelada"
        if hasattr(cita, "motivo_cancelacion"):
            cita.motivo_cancelacion = (request.form.get("motivo_cancelacion") or "").strip() or None
    else:
        flash("Accion de cita no valida.", "warning")
        return redirect(request.referrer or url_for("index"))

    db.session.commit()
    flash(f"Cita actualizada a estado: {cita.estado}.", "success")
    return redirect(request.referrer or url_for("index"))


@app.route("/fm/motos-represadas")
@login_required
def fm_motos_represadas():
    rol_actual = str(getattr(current_user, "rol", "") or "").strip().lower()
    if rol_actual not in ("admin", "administrador", "recepcionista", "mecanicos", "mecanico"):
        abort(403)
    limite = datetime.now() - timedelta(days=DIAS_MOTO_REPRESADA)
    campo_fecha = (
        OrdenTrabajo.fecha_inicio
        if hasattr(OrdenTrabajo, "fecha_inicio")
        else getattr(OrdenTrabajo, "fecha_ingreso", None)
    )
    filtros = [
        OrdenTrabajo.estado.notin_(["completada", "entregada", "cancelada", "finalizada"]),
    ]
    if campo_fecha is not None:
        filtros.append(campo_fecha.isnot(None))
        filtros.append(campo_fecha < limite)
    ordenes = OrdenTrabajo.query.filter(*filtros).all()
    items = [{"orden": o, "wa": _fm_links_whatsapp(o)} for o in ordenes]
    return render_template("fm_motos_represadas.html", items=items, dias_limite=DIAS_MOTO_REPRESADA)


@app.route("/fm/citas/crear-con-avance", methods=["POST"])
@login_required
def fm_crear_cita_con_avance():
    rol_actual = str(getattr(current_user, "rol", "") or "").strip().lower()
    if rol_actual not in ("admin", "administrador", "recepcionista"):
        abort(403)
    cliente_id = int(request.form["cliente_id"])
    motocicleta_id = int(request.form["motocicleta_id"])
    fecha_dt = datetime.strptime(request.form["fecha_hora"], "%Y-%m-%dT%H:%M")
    duracion_min = int(request.form.get("duracion_min") or 60)
    valor_est = _fm_money(request.form.get("valor_estimado"))
    avance = _fm_money(request.form.get("monto_avance"))
    metodo_pago = (request.form.get("metodo_pago_avance") or "").strip() or None

    if not _fm_cupo_disponible(fecha_dt, duracion_min):
        flash("No hay cupo disponible en la agenda para esa fecha y hora.", "danger")
        return redirect(request.referrer or url_for("index"))
    if valor_est > 0 and avance > valor_est:
        flash("El avance no puede ser mayor al costo aproximado.", "danger")
        return redirect(request.referrer or url_for("index"))

    kwargs = {
        "cliente_id": cliente_id,
        "motocicleta_id": motocicleta_id,
        "estado": "confirmada",
    }
    if hasattr(ReservaServicio, "fecha_hora"):
        kwargs["fecha_hora"] = fecha_dt
    elif hasattr(ReservaServicio, "fecha"):
        kwargs["fecha"] = fecha_dt
    if hasattr(ReservaServicio, "duracion_min"):
        kwargs["duracion_min"] = duracion_min
    if hasattr(ReservaServicio, "valor_estimado"):
        kwargs["valor_estimado"] = valor_est
    if hasattr(ReservaServicio, "monto_avance"):
        kwargs["monto_avance"] = avance
    if hasattr(ReservaServicio, "metodo_pago_avance"):
        kwargs["metodo_pago_avance"] = metodo_pago

    nueva = ReservaServicio(**kwargs)
    db.session.add(nueva)
    db.session.commit()
    flash("Cita creada con registro de avance correctamente.", "success")
    return redirect(request.referrer or url_for("index"))


@app.route("/fm/recordatorios-whatsapp")
@login_required
def fm_recordatorios_whatsapp():
    rol_actual = str(getattr(current_user, "rol", "") or "").strip().lower()
    if rol_actual not in ("admin", "administrador", "recepcionista"):
        abort(403)
    ordenes = OrdenTrabajo.query.all()
    pendientes = []
    for o in ordenes:
        if (
            getattr(o, "proximo_cambio_aceite_km", None)
            or getattr(o, "proximo_cambio_aceite_fecha", None)
            or getattr(o, "proxima_reparacion_sugerida", None)
        ):
            pendientes.append({"orden": o, "wa": _fm_links_whatsapp(o)})
    return render_template("fm_recordatorios_wa.html", pendientes=pendientes)


@app.route("/fm/usuarios/crear-admin", methods=["POST"])
@login_required
def fm_crear_segundo_admin():
    rol_actual = str(getattr(current_user, "rol", "") or "").strip().lower()
    if rol_actual not in ("admin", "administrador"):
        abort(403)
    nombre_completo = (request.form.get("nombre_completo") or request.form.get("nombre") or "").strip()
    nombre_usuario = (request.form.get("nombre_usuario") or request.form.get("username") or "").strip()
    password = request.form.get("password") or ""
    rol_nuevo = str(request.form.get("rol") or "administrador").strip().lower()
    if rol_nuevo not in ("admin", "administrador"):
        rol_nuevo = "administrador"
    if not (nombre_completo and nombre_usuario and password):
        flash("Completa nombre completo, usuario y contraseña para el nuevo administrador.", "warning")
        return redirect(request.referrer or url_for("index"))
    if Usuario.query.filter_by(nombre_usuario=nombre_usuario).first():
        flash("Ese nombre de usuario ya existe.", "danger")
        return redirect(request.referrer or url_for("index"))

    u_kwargs = {
        "nombre_completo": nombre_completo,
        "nombre_usuario": nombre_usuario,
        "rol": rol_nuevo,
    }
    if hasattr(Usuario, "password_hash"):
        u_kwargs["password_hash"] = generate_password_hash(password)
    elif hasattr(Usuario, "password"):
        u_kwargs["password"] = generate_password_hash(password)
    if hasattr(Usuario, "activo"):
        u_kwargs["activo"] = True

    db.session.add(Usuario(**u_kwargs))
    db.session.commit()
    flash("Nuevo usuario administrador creado correctamente.", "success")
    return redirect(request.referrer or url_for("index"))
# === FIN CAMBIOS FAMILIA MOTERA (6 REQUERIMIENTOS) ===



if __name__ == '__main__':
    try:
        init_db()
        app.run(host='0.0.0.0', port=5000, debug=os.getenv('FLASK_DEBUG', 'false').strip().lower() in ('1', 'true', 'yes'))
    except Exception as e:
        print("ERROR COMPLETO:")
        traceback.print_exc()

        


















from flask import make_response, send_from_directory

@app.route("/service-worker.js")
def service_worker():
    response = make_response(send_from_directory("static", "service-worker.js"))
    response.headers["Content-Type"] = "application/javascript"
    response.headers["Service-Worker-Allowed"] = "/"
    return response

@app.route("/favicon.ico")
def favicon():
    return send_from_directory("static/icons", "icon-192.png", mimetype="image/png")
