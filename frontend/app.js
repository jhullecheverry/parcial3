const { useState, useEffect } = React;

const API_URL = 'http://localhost:5000/api';

const MedicalAppointmentSystem = () => {
    const [activeTab, setActiveTab] = useState('register');
    const [patients, setPatients] = useState([]);
    const [appointments, setAppointments] = useState([]);
    const [doctors, setDoctors] = useState([]);
    const [loading, setLoading] = useState(false);

    const [patientForm, setPatientForm] = useState({
        name: '',
        email: '',
        phone: ''
    });

    const [appointmentForm, setAppointmentForm] = useState({
        patient_id: '',
        doctor_id: '',
        date: '',
        time: ''
    });

    const [message, setMessage] = useState({ text: '', type: '' });

    // Cargar datos iniciales
    useEffect(() => {
        fetchDoctors();
        fetchPatients();
        fetchAppointments();
    }, []);

    const showMessage = (text, type) => {
        setMessage({ text, type });
        setTimeout(() => setMessage({ text: '', type: '' }), 5000);
    };

    const fetchDoctors = async () => {
        try {
            const response = await fetch(`${API_URL}/doctors`);
            const data = await response.json();
            setDoctors(data);
        } catch (error) {
            console.error('Error al cargar doctores:', error);
        }
    };

    const fetchPatients = async () => {
        try {
            const response = await fetch(`${API_URL}/patients`);
            const data = await response.json();
            setPatients(data);
        } catch (error) {
            console.error('Error al cargar pacientes:', error);
        }
    };

    const fetchAppointments = async () => {
        try {
            const response = await fetch(`${API_URL}/appointments`);
            const data = await response.json();
            setAppointments(data);
        } catch (error) {
            console.error('Error al cargar citas:', error);
        }
    };

    const registerPatient = async () => {
        setLoading(true);
        try {
            const response = await fetch(`${API_URL}/patients`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(patientForm)
            });

            const data = await response.json();

            if (response.ok) {
                showMessage('Paciente registrado exitosamente', 'success');
                setPatientForm({ name: '', email: '', phone: '' });
                fetchPatients();
            } else {
                showMessage(data.error || 'Error al registrar paciente', 'error');
            }
        } catch (error) {
            showMessage('Error de conexión', 'error');
        } finally {
            setLoading(false);
        }
    };

    const createAppointment = async () => {
        setLoading(true);
        try {
            const response = await fetch(`${API_URL}/appointments`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    patient_id: parseInt(appointmentForm.patient_id),
                    doctor_id: parseInt(appointmentForm.doctor_id),
                    date: appointmentForm.date,
                    time: appointmentForm.time
                })
            });

            const data = await response.json();

            if (response.ok) {
                showMessage('Cita agendada exitosamente', 'success');
                setAppointmentForm({ patient_id: '', doctor_id: '', date: '', time: '' });
                fetchAppointments();
                setActiveTab('appointments');
            } else {
                showMessage(data.error || 'Error al agendar cita', 'error');
            }
        } catch (error) {
            showMessage('Error de conexión', 'error');
        } finally {
            setLoading(false);
        }
    };

    const cancelAppointment = async (id) => {
        try {
            const response = await fetch(`${API_URL}/appointments/${id}/cancel`, {
                method: 'PUT'
            });

            if (response.ok) {
                showMessage('Cita cancelada exitosamente', 'success');
                fetchAppointments();
            } else {
                showMessage('Error al cancelar cita', 'error');
            }
        } catch (error) {
            showMessage('Error de conexión', 'error');
        }
    };

    return (
        <div className="min-h-screen p-4">
            <div className="max-w-6xl mx-auto">
                <div className="bg-white rounded-2xl shadow-2xl overflow-hidden">
                    {/* Header */}
                    <div className="bg-gradient-to-r from-blue-600 to-indigo-600 p-6 text-white">
                        <h1 className="text-3xl font-bold">🏥 Sistema de Citas Médicas</h1>
                        <p className="mt-2 opacity-90">Gestión integral de citas y pacientes</p>
                    </div>

                    {/* Notificación */}
                    {message.text && (
                        <div
                            className={`p-4 ${message.type === 'success' ? 'bg-green-50 text-green-800' : 'bg-red-50 text-red-800'} border-l-4 ${message.type === 'success' ? 'border-green-500' : 'border-red-500'}`}
                            id="notification-message"
                        >
                            {message.text}
                        </div>
                    )}

                    {/* Tabs */}
                    <div className="flex border-b">
                        <button
                            onClick={() => setActiveTab('register')}
                            className={`flex-1 py-4 px-6 font-semibold ${activeTab === 'register' ? 'bg-blue-50 text-blue-600 border-b-2 border-blue-600' : 'text-gray-600 hover:bg-gray-50'}`}
                            id="tab-register"
                        >
                            👤 Registrar Paciente
                        </button>
                        <button
                            onClick={() => setActiveTab('appointment')}
                            className={`flex-1 py-4 px-6 font-semibold ${activeTab === 'appointment' ? 'bg-blue-50 text-blue-600 border-b-2 border-blue-600' : 'text-gray-600 hover:bg-gray-50'}`}
                            id="tab-appointment"
                        >
                            📅 Agendar Cita
                        </button>
                        <button
                            onClick={() => setActiveTab('appointments')}
                            className={`flex-1 py-4 px-6 font-semibold ${activeTab === 'appointments' ? 'bg-blue-50 text-blue-600 border-b-2 border-blue-600' : 'text-gray-600 hover:bg-gray-50'}`}
                            id="tab-appointments"
                        >
                            📋 Ver Citas ({appointments.filter(a => a.status === 'scheduled').length})
                        </button>
                    </div>

                    {/* Contenido */}
                    <div className="p-8">
                        {/* REGISTRO DE PACIENTE */}
                        {activeTab === 'register' && (
                            <div className="max-w-2xl mx-auto">
                                <h2 className="text-2xl font-bold text-gray-800 mb-6">Registro de Nuevo Paciente</h2>
                                <div className="space-y-6" id="patient-form">
                                    <div>
                                        <label className="block text-sm font-medium text-gray-700 mb-2">
                                            Nombre Completo
                                        </label>
                                        <input
                                            type="text"
                                            value={patientForm.name}
                                            onChange={(e) => setPatientForm({...patientForm, name: e.target.value})}
                                            className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                                            placeholder="Juan Pérez"
                                            id="patient-name"
                                        />
                                    </div>
                                    <div>
                                        <label className="block text-sm font-medium text-gray-700 mb-2">
                                            Email
                                        </label>
                                        <input
                                            type="email"
                                            value={patientForm.email}
                                            onChange={(e) => setPatientForm({...patientForm, email: e.target.value})}
                                            className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                                            placeholder="juan@example.com"
                                            id="patient-email"
                                        />
                                    </div>
                                    <div>
                                        <label className="block text-sm font-medium text-gray-700 mb-2">
                                            Teléfono (10 dígitos)
                                        </label>
                                        <input
                                            type="tel"
                                            value={patientForm.phone}
                                            onChange={(e) => setPatientForm({...patientForm, phone: e.target.value})}
                                            className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                                            placeholder="3001234567"
                                            id="patient-phone"
                                        />
                                    </div>
                                    <button
                                        onClick={registerPatient}
                                        disabled={loading}
                                        className="w-full bg-gradient-to-r from-blue-600 to-indigo-600 text-white py-3 rounded-lg font-semibold hover:from-blue-700 hover:to-indigo-700 disabled:opacity-50"
                                        id="submit-patient"
                                    >
                                        {loading ? 'Procesando...' : 'Registrar Paciente'}
                                    </button>
                                </div>

                                {patients.length > 0 && (
                                    <div className="mt-8">
                                        <h3 className="text-lg font-semibold text-gray-800 mb-4">Pacientes Registrados</h3>
                                        <div className="space-y-2">
                                            {patients.map(patient => (
                                                <div key={patient.id} className="bg-gray-50 p-4 rounded-lg border border-gray-200">
                                                    <p className="font-medium text-gray-800">{patient.name}</p>
                                                    <p className="text-sm text-gray-600">{patient.email} • {patient.phone}</p>
                                                </div>
                                            ))}
                                        </div>
                                    </div>
                                )}
                            </div>
                        )}

                        {/* AGENDAR CITA */}
                        {activeTab === 'appointment' && (
                            <div className="max-w-2xl mx-auto">
                                <h2 className="text-2xl font-bold text-gray-800 mb-6">Agendar Nueva Cita</h2>

                                {patients.length === 0 ? (
                                    <div className="bg-yellow-50 border-l-4 border-yellow-500 p-4 rounded">
                                        <p className="text-yellow-800">
                                            Primero debes registrar al menos un paciente antes de agendar citas.
                                        </p>
                                    </div>
                                ) : (
                                    <div className="space-y-6" id="appointment-form">
                                        <div>
                                            <label className="block text-sm font-medium text-gray-700 mb-2">
                                                Seleccionar Paciente
                                            </label>
                                            <select
                                                value={appointmentForm.patient_id}
                                                onChange={(e) => setAppointmentForm({...appointmentForm, patient_id: e.target.value})}
                                                className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                                                id="appointment-patient"
                                            >
                                                <option value="">-- Seleccione un paciente --</option>
                                                {patients.map(p => (
                                                    <option key={p.id} value={p.id}>
                                                        {p.name} ({p.email})
                                                    </option>
                                                ))}
                                            </select>
                                        </div>
                                        <div>
                                            <label className="block text-sm font-medium text-gray-700 mb-2">
                                                Seleccionar Doctor
                                            </label>
                                            <select
                                                value={appointmentForm.doctor_id}
                                                onChange={(e) => setAppointmentForm({...appointmentForm, doctor_id: e.target.value})}
                                                className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                                                id="appointment-doctor"
                                            >
                                                <option value="">-- Seleccione un doctor --</option>
                                                {doctors.map(d => (
                                                    <option key={d.id} value={d.id}>
                                                        {d.name} - {d.specialty}
                                                    </option>
                                                ))}
                                            </select>
                                        </div>
                                        <div>
                                            <label className="block text-sm font-medium text-gray-700 mb-2">
                                                Fecha
                                            </label>
                                            <input
                                                type="date"
                                                value={appointmentForm.date}
                                                onChange={(e) => setAppointmentForm({...appointmentForm, date: e.target.value})}
                                                className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                                                min={new Date().toISOString().split('T')[0]}
                                                id="appointment-date"
                                            />
                                        </div>
                                        <div>
                                            <label className="block text-sm font-medium text-gray-700 mb-2">
                                                Hora
                                            </label>
                                            <select
                                                value={appointmentForm.time}
                                                onChange={(e) => setAppointmentForm({...appointmentForm, time: e.target.value})}
                                                className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                                                id="appointment-time"
                                            >
                                                <option value="">-- Seleccione una hora --</option>
                                                <option value="08:00">08:00 AM</option>
                                                <option value="09:00">09:00 AM</option>
                                                <option value="10:00">10:00 AM</option>
                                                <option value="11:00">11:00 AM</option>
                                                <option value="14:00">02:00 PM</option>
                                                <option value="15:00">03:00 PM</option>
                                                <option value="16:00">04:00 PM</option>
                                                <option value="17:00">05:00 PM</option>
                                            </select>
                                        </div>
                                        <button
                                            onClick={createAppointment}
                                            disabled={loading}
                                            className="w-full bg-gradient-to-r from-green-600 to-emerald-600 text-white py-3 rounded-lg font-semibold hover:from-green-700 hover:to-emerald-700 disabled:opacity-50"
                                            id="submit-appointment"
                                        >
                                            {loading ? 'Procesando...' : 'Confirmar Cita'}
                                        </button>
                                    </div>
                                )}
                            </div>
                        )}

                        {/* LISTA DE CITAS */}
                        {activeTab === 'appointments' && (
                            <div>
                                <h2 className="text-2xl font-bold text-gray-800 mb-6">Citas Agendadas</h2>

                                {appointments.length === 0 ? (
                                    <div className="text-center py-12">
                                        <p className="text-gray-500 text-lg">📅 No hay citas agendadas</p>
                                    </div>
                                ) : (
                                    <div className="grid gap-4" id="appointments-list">
                                        {appointments.map(apt => (
                                            <div
                                                key={apt.id}
                                                className={`border rounded-lg p-6 ${apt.status === 'scheduled' ? 'bg-white border-blue-200' : 'bg-gray-50 border-gray-200 opacity-60'}`}
                                                data-appointment-id={apt.id}
                                            >
                                                <div className="flex justify-between items-start">
                                                    <div className="flex-1">
                                                        <div className="mb-2">
                                                            <span className={`px-3 py-1 rounded-full text-xs font-semibold ${apt.status === 'scheduled' ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'}`}>
                                                                {apt.status === 'scheduled' ? '✅ Agendada' : '❌ Cancelada'}
                                                            </span>
                                                        </div>
                                                        <p className="text-lg font-semibold text-gray-800">{apt.patient_name}</p>
                                                        <p className="text-gray-600 mt-1">
                                                            <strong>Doctor:</strong> {apt.doctor_name}
                                                        </p>
                                                        <p className="text-gray-600 mt-1">
                                                            <strong>Fecha:</strong> {apt.date} a las {apt.time}
                                                        </p>
                                                    </div>

                                                    {apt.status === 'scheduled' && (
                                                        <button
                                                            onClick={() => cancelAppointment(apt.id)}
                                                            className="ml-4 px-4 py-2 bg-red-500 text-white rounded-lg hover:bg-red-600 transition-colors"
                                                            data-cancel-appointment={apt.id}
                                                        >
                                                            ❌ Cancelar
                                                        </button>
                                                    )}
                                                </div>
                                            </div>
                                        ))}
                                    </div>
                                )}
                            </div>
                        )}
                    </div>
                </div>
            </div>
        </div>
    );
};

// Renderizar la aplicación
ReactDOM.render(<MedicalAppointmentSystem />, document.getElementById('root'));