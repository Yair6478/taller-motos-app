<?php
// Recibe los datos del formulario en formato JSON
$datos = json_decode(file_get_contents("php://input"));

// Verifica si se recibieron los datos correctamente
if ($datos) {
    // Procesa los datos del formulario (ejemplo: guardarlos en un archivo de texto)
    $nombre = $datos->nombre;
    $email = $datos->email;
    $telefono = $datos->telefono;
    $fecha = $datos->fecha;
    $hora = $datos->hora;
    $mensaje = $datos->mensaje;

    $contenido = "Nombre: " . $nombre . "\n";
    $contenido .= "Email: " . $email . "\n";
    $contenido .= "Teléfono: " . $telefono . "\n";
    $contenido .= "Fecha: " . $fecha . "\n";
    $contenido .= "Hora: " . $hora . "\n";
    $contenido .= "Mensaje: " . $mensaje . "\n\n";

    // Guarda los datos en un archivo de texto llamado "mensajes.txt"
    file_put_contents("mensajes.txt", $contenido, FILE_APPEND);

    // Responde con un objeto JSON indicando éxito
    $respuesta = array("exito" => true);
    echo json_encode($respuesta);
} else {
    // Responde con un objeto JSON indicando error
    $respuesta = array("exito" => false);
    echo json_encode($respuesta);
}
?>