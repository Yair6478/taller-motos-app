function generarOpcionesFechaHora() {
    // Obtiene la fecha actual
    const fechaActual = new Date();
    const anioActual = fechaActual.getFullYear();
    const mesActual = fechaActual.getMonth(); // 0-11 (enero es 0)

    // Define las fechas disponibles para el mes actual
    const fechasDisponibles = [];
    const ultimoDiaMes = new Date(anioActual, mesActual + 1, 0).getDate(); // Obtiene el último día del mes
    for (let dia = 1; dia <= ultimoDiaMes; dia++) {
        const fecha = `${anioActual}-${(mesActual + 1).toString().padStart(2, '0')}-${dia.toString().padStart(2, '0')}`;
        fechasDisponibles.push(fecha);
    }

    const horasDisponibles = [
        "08:00",
        "09:00",
        "10:00",
        "11:00",
        "12:00",
        "13:00",
        "14:00",
        "15:00",
        "16:00",
    ];

    // Obtiene los elementos del formulario
    const fechaInput = document.getElementById("fecha");
    const horaInput = document.getElementById("hora");

    // Limpia las opciones existentes
    fechaInput.innerHTML = "";
    horaInput.innerHTML = "";

    // Genera las opciones de fecha
    fechasDisponibles.forEach((fecha) => {
        const option = document.createElement("option");
        option.value = fecha;
        option.textContent = fecha;
        fechaInput.appendChild(option);
    });

    // Genera las opciones de hora
    horasDisponibles.forEach((hora) => {
        const option = document.createElement("option");
        option.value = hora;
        option.textContent = hora;
        horaInput.appendChild(option);
    });
}

// Llama a la función cuando se carga la página
document.addEventListener("DOMContentLoaded", generarOpcionesFechaHora);

// Función para validar el formulario
function validarFormulario(event) {
    event.preventDefault(); // Evita que el formulario se envíe automáticamente

    // Obtiene los valores de los campos del formulario
    const nombre = document.getElementById("nombre").value.trim();
    const email = document.getElementById("email").value.trim();
    const telefono = document.getElementById("telefono").value.trim();
    const fecha = document.getElementById("fecha").value;
    const hora = document.getElementById("hora").value;
    const mensaje = document.getElementById("mensaje").value.trim();

    // Expresiones regulares para validar el email y el teléfono
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    const telefonoRegex = /^\d{10}$/; // 10 dígitos

    // Bandera para verificar si hay errores
    let errores = false;
    let primerCampoConError = null; // Para enfocar el primer campo con error

    // Valida el nombre
    if (nombre === "") {
        mostrarError("nombre", "Por favor, ingresa tu nombre.");
        errores = true;
        if (!primerCampoConError) primerCampoConError = document.getElementById("nombre");
    } else {
        ocultarError("nombre");
    }

    // Valida el email
    if (!emailRegex.test(email)) {
        mostrarError("email", "Por favor, ingresa un email válido.");
        errores = true;
        if (!primerCampoConError) primerCampoConError = document.getElementById("email");
    } else {
        ocultarError("email");
    }

    // Valida el teléfono
    if (!telefonoRegex.test(telefono)) {
        mostrarError("telefono", "Por favor, ingresa un teléfono válido (10 dígitos).");
        errores = true;
        if (!primerCampoConError) primerCampoConError = document.getElementById("telefono");
    } else {
        ocultarError("telefono");
    }

    // Valida la fecha
    if (fecha === "") {
        mostrarError("fecha", "Por favor, selecciona una fecha.");
        errores = true;
        if (!primerCampoConError) primerCampoConError = document.getElementById("fecha");
    } else {
        ocultarError("fecha");
    }

    // Valida la hora
    if (hora === "") {
        mostrarError("hora", "Por favor, selecciona una hora.");
        errores = true;
        if (!primerCampoConError) primerCampoConError = document.getElementById("hora");
    } else {
        ocultarError("hora");
    }

    // Valida el mensaje
    if (mensaje === "") {
        mostrarError("mensaje", "Por favor, ingresa un mensaje.");
        errores = true;
        if (!primerCampoConError) primerCampoConError = document.getElementById("mensaje");
    } else {
        ocultarError("mensaje");
    }

    // Si no hay errores, envía el formulario
    if (!errores) {
        // Crea un objeto con los datos del formulario
        const datos = {
            nombre: nombre,
            email: email,
            telefono: telefono,
            fecha: fecha,
            hora: hora,
            mensaje: mensaje,
        };

        // Envía los datos del formulario a un servidor (MODIFICADO PARA FLASK)
        enviarFormulario(datos);
    } else if (primerCampoConError) {
        primerCampoConError.focus(); // Enfoca el primer campo con error
    }
}

// Función para enviar el formulario a un servidor (MODIFICADO PARA FLASK)
function enviarFormulario(datos) {
    fetch("/enviar_mantenimiento", { // <--- URL modificada para la ruta de Flask
        method: "POST",
        body: JSON.stringify(datos),
        headers: {
            "Content-Type": "application/json",
        },
    })
    .then((respuesta) => respuesta.json())
    .then((datos) => {
        if (datos.exito) {
            alert("Cita de mantenimiento agendada correctamente.");
            document.getElementById("form-mantenimiento").reset(); // Restablece el formulario (ID ajustado)
            // Aquí podrías mostrar un mensaje de éxito más elegante en la página
        } else {
            alert("Error al agendar la cita de mantenimiento.");
        }
    })
    .catch((error) => {
        console.error("Error:", error);
        alert("Error al agendar la cita de mantenimiento.");
    });
}

// Función para mostrar un mensaje de error
function mostrarError(campo, mensaje) {
    const campoInput = document.getElementById(campo);
    const mensajeError = campoInput.nextElementSibling;
    mensajeError.textContent = mensaje;
    campoInput.classList.add("error"); // Agrega la clase 'error' al input
}

// Función para ocultar un mensaje de error
function ocultarError(campo) {
    const campoInput = document.getElementById(campo);
    const mensajeError = campoInput.nextElementSibling;
    mensajeError.textContent = "";
    campoInput.classList.remove("error"); // Elimina la clase 'error' del input
}

// Obtener los campos del formulario para la validación en tiempo real
const nombreInput = document.getElementById("nombre");
const emailInput = document.getElementById("email");
const telefonoInput = document.getElementById("telefono");
const fechaInput = document.getElementById("fecha");
const horaInput = document.getElementById("hora");
const mensajeInput = document.getElementById("mensaje");

// Agrega listeners para la validación en tiempo real (blur event)
nombreInput.addEventListener("blur", () => validarCampo(nombreInput, "Por favor, ingresa tu nombre."));
emailInput.addEventListener("blur", () => validarCampo(emailInput, "Por favor, ingresa un email válido.", /^[^\s@]+@[^\s@]+\.[^\s@]+$/));
telefonoInput.addEventListener("blur", () => validarCampo(telefonoInput, "Por favor, ingresa un teléfono válido (10 dígitos).", /^\d{10}$/));
fechaInput.addEventListener("change", () => validarCampo(fechaInput, "Por favor, selecciona una fecha."));
horaInput.addEventListener("change", () => validarCampo(horaInput, "Por favor, selecciona una hora."));
mensajeInput.addEventListener("blur", () => validarCampo(mensajeInput, "Por favor, ingresa un mensaje."));

// Función genérica para validar un campo
function validarCampo(campoInput, mensajeError, regex) {
    const valor = campoInput.value.trim();
    if (valor === "" || (regex && !regex.test(valor))) {
        mostrarError(campoInput.id, mensajeError);
    } else {
        ocultarError(campoInput.id);
    }
}

// Agrega un listener para el evento submit del formulario
const formulario = document.getElementById("form-mantenimiento"); // ID del formulario de mantenimiento
formulario.addEventListener("submit", validarFormulario);