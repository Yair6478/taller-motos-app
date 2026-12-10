import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT

def create_test_database():
    try:
        # Conectar a PostgreSQL
        conn = psycopg2.connect(
            dbname='postgres',
            user='yair6478',
            password='jorge1964',
            host='localhost',
            port='5432'
        )
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        cursor = conn.cursor()
        
        # Verificar si la base de datos de prueba existe
        cursor.execute("SELECT 1 FROM pg_database WHERE datname = 'taller_motos_test'")
        exists = cursor.fetchone()
        
        if not exists:
            # Crear la base de datos de prueba
            cursor.execute('CREATE DATABASE taller_motos_test')
            print("Base de datos de prueba 'taller_motos_test' creada exitosamente")
        else:
            print("La base de datos de prueba 'taller_motos_test' ya existe")
        
        cursor.close()
        conn.close()
        
        # Conectar a la base de datos de prueba para crear las tablas
        conn_test = psycopg2.connect(
            dbname='taller_motos_test',
            user='yair6478',
            password='jorge1964',
            host='localhost',
            port='5432'
        )
        cursor_test = conn_test.cursor()
        
        # Crear las tablas necesarias
        cursor_test.execute("""
        CREATE TABLE IF NOT EXISTS usuarios (
            id SERIAL PRIMARY KEY,
            nombre_usuario VARCHAR(80) UNIQUE NOT NULL,
            password_hash VARCHAR(200) NOT NULL,
            rol VARCHAR(20) NOT NULL
        )
        """)
        
        cursor_test.execute("""
        CREATE TABLE IF NOT EXISTS clientes (
            id SERIAL PRIMARY KEY,
            nombre VARCHAR(50) NOT NULL,
            email VARCHAR(100),
            telefono VARCHAR(20)
        )
        """)
        
        cursor_test.execute("""
        CREATE TABLE IF NOT EXISTS motocicletas (
            id SERIAL PRIMARY KEY,
            marca VARCHAR(50) NOT NULL,
            modelo VARCHAR(50),
            placa VARCHAR(10) UNIQUE,
            cliente_id INTEGER REFERENCES clientes(id)
        )
        """)
        
        cursor_test.execute("""
        CREATE TABLE IF NOT EXISTS servicios (
            id SERIAL PRIMARY KEY,
            nombre VARCHAR(100) NOT NULL UNIQUE,
            codigo VARCHAR(20) UNIQUE,
            descripcion TEXT,
            precio NUMERIC(10,2) DEFAULT 0.00,
            es_adicional BOOLEAN DEFAULT FALSE
        )
        """)
        
        cursor_test.execute("""
        CREATE TABLE IF NOT EXISTS reservas_servicio (
            id SERIAL PRIMARY KEY,
            nombre_cliente VARCHAR(50) NOT NULL,
            email VARCHAR(100),
            telefono VARCHAR(20),
            fecha_hora TIMESTAMP NOT NULL,
            mensaje TEXT,
            tipo_servicio INTEGER REFERENCES servicios(id),
            motocicleta_id INTEGER REFERENCES motocicletas(id),
            cliente_id INTEGER REFERENCES clientes(id),
            estado VARCHAR(20) DEFAULT 'Pendiente'
        )
        """)
        
        cursor_test.execute("""
        CREATE TABLE IF NOT EXISTS ordenes_trabajo (
            id SERIAL PRIMARY KEY,
            reserva_servicio_id INTEGER REFERENCES reservas_servicio(id) NOT NULL,
            mecanico_id INTEGER REFERENCES usuarios(id) NOT NULL,
            diagnostico TEXT,
            estado VARCHAR(20) DEFAULT 'Pendiente',
            fecha_inicio TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            fecha_fin TIMESTAMP
        )
        """)
        
        cursor_test.execute("""
        CREATE TABLE IF NOT EXISTS facturas (
            id SERIAL PRIMARY KEY,
            numero_factura VARCHAR(20) UNIQUE NOT NULL,
            fecha_emision TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            orden_trabajo_id INTEGER REFERENCES ordenes_trabajo(id) NOT NULL,
            subtotal NUMERIC(10,2) NOT NULL,
            iva NUMERIC(10,2) NOT NULL,
            total NUMERIC(10,2) NOT NULL,
            estado VARCHAR(20) DEFAULT 'Pendiente',
            metodo_pago VARCHAR(50),
            notas TEXT
        )
        """)
        
        conn_test.commit()
        print("Tablas creadas exitosamente en la base de datos de prueba")
        
        cursor_test.close()
        conn_test.close()
        
    except Exception as e:
        print(f"Error: {str(e)}")
        raise e

if __name__ == "__main__":
    create_test_database() 