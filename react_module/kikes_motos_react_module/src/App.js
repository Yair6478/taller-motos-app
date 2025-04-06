import React from 'react';
import AppointmentForm from './components/AppointmentForm';
import './App.css'; // Asegúrate de que este archivo exista o comenta la línea si no lo usas

function App() {
  return (
    <div className="App">
      <header className="App-header">
        <h1>Formulario de Citas Kike's Motos</h1>
      </header>
      <main>
        <AppointmentForm />
      </main>
    </div>
  );
}

export default App;