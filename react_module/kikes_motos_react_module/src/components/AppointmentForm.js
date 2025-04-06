import React, { useState } from 'react';

// Componente funcional para el formulario de solicitud de citas
function AppointmentForm() {
  const [name, setName] = useState('');
  const [phone, setPhone] = useState('');
  const [date, setDate] = useState('');
  const [time, setTime] = useState('');
  const [motorcycleModel, setMotorcycleModel] = useState('');
  const [comments, setComments] = useState('');

  const handleSubmit = (event) => {
    event.preventDefault();
    // Aquí se realizaría la lógica para enviar la solicitud de cita
    console.log('Cita solicitada:', { name, phone, date, time, motorcycleModel, comments });
    alert('Su solicitud de cita ha sido enviada.');
    // Limpiar el formulario
    setName('');
    setPhone('');
    setDate('');
    setTime('');
    setMotorcycleModel('');
    setComments('');
  };

  return (
    <div style={styles.container}>
      <h2>Solicitar Cita</h2>
      <form onSubmit={handleSubmit} style={styles.form}>
        <div style={styles.formGroup}>
          <label htmlFor="name" style={styles.label}>Nombre:</label>
          <input
            type="text"
            id="name"
            value={name}
            onChange={(e) => setName(e.target.value)}
            required
            style={styles.input}
          />
        </div>
        <div style={styles.formGroup}>
          <label htmlFor="phone" style={styles.label}>Teléfono:</label>
          <input
            type="tel"
            id="phone"
            value={phone}
            onChange={(e) => setPhone(e.target.value)}
            required
            style={styles.input}
          />
        </div>
        <div style={styles.formGroup}>
          <label htmlFor="date" style={styles.label}>Fecha:</label>
          <input
            type="date"
            id="date"
            value={date}
            onChange={(e) => setDate(e.target.value)}
            required
            style={styles.input}
          />
        </div>
        <div style={styles.formGroup}>
          <label htmlFor="time" style={styles.label}>Hora:</label>
          <input
            type="time"
            id="time"
            value={time}
            onChange={(e) => setTime(e.target.value)}
            required
            style={styles.input}
          />
        </div>
        <div style={styles.formGroup}>
          <label htmlFor="motorcycleModel" style={styles.label}>Modelo de Moto:</label>
          <input
            type="text"
            id="motorcycleModel"
            value={motorcycleModel}
            onChange={(e) => setMotorcycleModel(e.target.value)}
            style={styles.input}
          />
        </div>
        <div style={styles.formGroup}>
          <label htmlFor="comments" style={styles.label}>Comentarios Adicionales:</label>
          <textarea
            id="comments"
            value={comments}
            onChange={(e) => setComments(e.target.value)}
            style={styles.textarea}
          />
        </div>
        <button type="submit" style={styles.button}>Solicitar Cita</button>
      </form>
    </div>
  );
}

// Estilos en línea (puedes moverlos a un archivo CSS aparte en src/assets/styles)
const styles = {
  container: {
    padding: '20px',
    border: '1px solid #ccc',
    borderRadius: '5px',
    maxWidth: '500px',
    margin: '20px auto',
    backgroundColor: '#f9f9f9',
  },
  form: {
    display: 'flex',
    flexDirection: 'column',
  },
  formGroup: {
    marginBottom: '15px',
  },
  label: {
    fontWeight: 'bold',
    marginBottom: '5px',
    display: 'block',
  },
  input: {
    padding: '10px',
    border: '1px solid #ddd',
    borderRadius: '3px',
    fontSize: '16px',
    width: '100%',
    boxSizing: 'border-box',
  },
  textarea: {
    padding: '10px',
    border: '1px solid #ddd',
    borderRadius: '3px',
    fontSize: '16px',
    width: '100%',
    minHeight: '100px',
    boxSizing: 'border-box',
  },
  button: {
    backgroundColor: '#007bff',
    color: 'white',
    padding: '12px 20px',
    border: 'none',
    borderRadius: '5px',
    cursor: 'pointer',
    fontSize: '18px',
  },
};

export default AppointmentForm;