const express = require('express');
const { Client } = require('pg');
const bodyParser = require('body-parser');
const cors = require('cors');
const path = require('path');

const app = express();
const port = 3000;

// Configuración de la conexión a la base de datos
const client = new Client({
    user: 'yair6478',
    host: 'localhost',
    database: 'taller_motos',
    password: 'jorge1964',
    port: 5432,
});

client.connect();

app.use(cors());
app.use(bodyParser.json());

// Configurar el middleware express.static para servir archivos estáticos
app.use(express.static('C:\\Users\\USUARIO\\OneDrive\\Desktop\\DiseñoFrontend'));

app.post('/agendar-cita', (req, res) => {
    const { nombre, email, telefono, fecha, hora, mensaje } = req.body;
    if (!nombre || !email || !telefono || !fecha || !hora || !mensaje) {
        return res.status(400).json({ success: false, error: 'Faltan datos en el formulario' });
    }
    // Verificar si la cita ya existe
    client.query(
        'SELECT * FROM citas WHERE fecha = $1 AND hora = $2',
        [fecha, hora],
        (err, result) => {
            if (err) {
                console.error('Error al verificar la cita:', err);
                return res.status(500).json({ success: false, error: err.message });
            } else if (result.rows.length > 0) {
                return res.status(400).json({ success: false, error: 'La cita ya existe' });
            } else {
                // Insertar la nueva cita
                client.query(
                    'INSERT INTO citas (nombre, email, telefono, fecha, hora, mensaje) VALUES ($1, $2, $3, $4, $5, $6)',
                    [nombre, email, telefono, fecha, hora, mensaje],
                    (err, result) => {
                        if (err) {
                            console.error('Error al agendar la cita:', err);
                            return res.status(500).json({ success: false, error: err.message });
                        } else {
                            return res.json({ success: true });
                        }
                    }
                );
            }
        }
    );
});

app.listen(port, () => {
    console.log(`Servidor escuchando en el puerto ${port}`);
});