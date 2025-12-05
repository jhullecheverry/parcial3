from flask import Flask, request, jsonify
from flask_cors import CORS
from datetime import datetime
import re

app = Flask(__name__)
CORS(app)

# Base de datos en memoria
patients = []
appointments = []
doctors = [
    {'id': 1, 'name': 'Dr. García', 'specialty': 'Medicina General'},
    {'id': 2, 'name': 'Dra. Martínez', 'specialty': 'Pediatría'},
    {'id': 3, 'name': 'Dr. López', 'specialty': 'Cardiología'}
]

patient_id_counter = 1
appointment_id_counter = 1


def validate_email(email):
    """Valida formato de email"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None


def validate_phone(phone):
    """Valida que el teléfono tenga 10 dígitos"""
    cleaned = re.sub(r'[^\d]', '', phone)
    return len(cleaned) == 10


@app.route('/api/patients', methods=['POST'])
def register_patient():
    """Registra un nuevo paciente con validaciones"""
    global patient_id_counter

    data = request.get_json()

    # Validar campos requeridos
    if not data.get('name') or not data.get('email') or not data.get('phone'):
        return jsonify({'error': 'Todos los campos son obligatorios'}), 400

    # Validar email
    if not validate_email(data['email']):
        return jsonify({'error': 'Email inválido'}), 400

    # Validar teléfono
    if not validate_phone(data['phone']):
        return jsonify({'error': 'Teléfono debe tener 10 dígitos'}), 400

    # Verificar email duplicado
    if any(p['email'] == data['email'] for p in patients):
        return jsonify({'error': 'Email ya registrado'}), 400

    patient = {
        'id': patient_id_counter,
        'name': data['name'],
        'email': data['email'],
        'phone': data['phone'],
        'registered_at': datetime.now().isoformat()
    }

    patients.append(patient)
    patient_id_counter += 1

    return jsonify(patient), 201


@app.route('/api/patients', methods=['GET'])
def get_patients():
    """Lista todos los pacientes"""
    return jsonify(patients), 200


@app.route('/api/patients/<int:patient_id>', methods=['GET'])
def get_patient(patient_id):
    """Obtiene un paciente específico"""
    patient = next((p for p in patients if p['id'] == patient_id), None)
    if not patient:
        return jsonify({'error': 'Paciente no encontrado'}), 404
    return jsonify(patient), 200


@app.route('/api/appointments', methods=['POST'])
def create_appointment():
    """Crea una nueva cita médica con validación de solapamiento"""
    global appointment_id_counter

    data = request.get_json()

    # Validar campos requeridos
    required_fields = ['patient_id', 'doctor_id', 'date', 'time']
    if not all(field in data for field in required_fields):
        return jsonify({'error': 'Todos los campos son obligatorios'}), 400

    # Validar que el paciente existe
    patient = next((p for p in patients if p['id'] == data['patient_id']), None)
    if not patient:
        return jsonify({'error': 'Paciente no encontrado'}), 404

    # Validar que el doctor existe
    doctor = next((d for d in doctors if d['id'] == data['doctor_id']), None)
    if not doctor:
        return jsonify({'error': 'Doctor no encontrado'}), 404

    # Validar fecha (no puede ser en el pasado)
    try:
        appointment_date = datetime.strptime(data['date'], '%Y-%m-%d').date()
        if appointment_date < datetime.now().date():
            return jsonify({'error': 'No se pueden agendar citas en el pasado'}), 400
    except ValueError:
        return jsonify({'error': 'Formato de fecha inválido'}), 400

    # Verificar solapamiento de horarios para el mismo doctor
    overlap = any(
        apt['doctor_id'] == data['doctor_id'] and
        apt['date'] == data['date'] and
        apt['time'] == data['time'] and
        apt['status'] == 'scheduled'
        for apt in appointments
    )

    if overlap:
        return jsonify({'error': 'El doctor ya tiene una cita en ese horario'}), 409

    appointment = {
        'id': appointment_id_counter,
        'patient_id': data['patient_id'],
        'patient_name': patient['name'],
        'doctor_id': data['doctor_id'],
        'doctor_name': doctor['name'],
        'date': data['date'],
        'time': data['time'],
        'status': 'scheduled',
        'created_at': datetime.now().isoformat()
    }

    appointments.append(appointment)
    appointment_id_counter += 1

    return jsonify(appointment), 201


@app.route('/api/appointments', methods=['GET'])
def get_appointments():
    """Lista todas las citas"""
    status_filter = request.args.get('status')

    if status_filter:
        filtered = [apt for apt in appointments if apt['status'] == status_filter]
        return jsonify(filtered), 200

    return jsonify(appointments), 200


@app.route('/api/appointments/<int:appointment_id>', methods=['GET'])
def get_appointment(appointment_id):
    """Obtiene una cita específica"""
    appointment = next((a for a in appointments if a['id'] == appointment_id), None)
    if not appointment:
        return jsonify({'error': 'Cita no encontrada'}), 404
    return jsonify(appointment), 200


@app.route('/api/appointments/<int:appointment_id>/cancel', methods=['PUT'])
def cancel_appointment(appointment_id):
    """Cancela una cita existente"""
    appointment = next((a for a in appointments if a['id'] == appointment_id), None)

    if not appointment:
        return jsonify({'error': 'Cita no encontrada'}), 404

    if appointment['status'] == 'cancelled':
        return jsonify({'error': 'La cita ya está cancelada'}), 400

    appointment['status'] = 'cancelled'
    appointment['cancelled_at'] = datetime.now().isoformat()

    return jsonify(appointment), 200


@app.route('/api/doctors', methods=['GET'])
def get_doctors():
    """Lista todos los doctores disponibles"""
    return jsonify(doctors), 200


@app.route('/api/appointments/available', methods=['GET'])
def get_available_slots():
    """Lista horarios disponibles para un doctor en una fecha específica"""
    doctor_id = request.args.get('doctor_id', type=int)
    date = request.args.get('date')

    if not doctor_id or not date:
        return jsonify({'error': 'doctor_id y date son requeridos'}), 400

    # Horarios disponibles
    all_slots = ['08:00', '09:00', '10:00', '11:00', '14:00', '15:00', '16:00', '17:00']

    # Horarios ocupados
    occupied = [
        apt['time'] for apt in appointments
        if apt['doctor_id'] == doctor_id and
           apt['date'] == date and
           apt['status'] == 'scheduled'
    ]

    available = [slot for slot in all_slots if slot not in occupied]

    return jsonify({'available_slots': available}), 200


@app.route('/api/health', methods=['GET'])
def health_check():
    """Endpoint para verificar que el servidor está funcionando"""
    return jsonify({'status': 'healthy', 'message': 'API funcionando correctamente'}), 200


@app.route('/api/reset', methods=['POST'])
def reset_data():
    """Endpoint para resetear los datos (útil para pruebas)"""
    global patients, appointments, patient_id_counter, appointment_id_counter
    patients = []
    appointments = []
    patient_id_counter = 1
    appointment_id_counter = 1
    return jsonify({'message': 'Datos reseteados exitosamente'}), 200


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)