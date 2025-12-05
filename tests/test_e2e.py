"""
Pruebas E2E para el Sistema de Citas Médicas
Usando Playwright para automatización del navegador

Casos de prueba implementados:
1. Flujo completo: Registro de paciente + Agendamiento exitoso
2. Validación de email inválido
3. Validación de campos vacíos
4. Validación de teléfono inválido
5. Intento de agendar cita en horario ocupado
6. Cancelación de cita exitosa
"""

import pytest
from playwright.sync_api import Page, expect
import requests
import time

# Configuración de URLs
API_URL = "http://localhost:5000/api"
APP_URL = "http://localhost:3000"  # Ajustar según el puerto del frontend


@pytest.fixture(scope="function", autouse=True)
def reset_database():
    """Resetea la base de datos antes de cada prueba"""
    try:
        requests.post(f"{API_URL}/reset")
    except:
        pass
    yield


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
    """Configuración del navegador"""
    return {
        **browser_context_args,
        "viewport": {"width": 1920, "height": 1080},
    }


class TestPatientRegistration:
    """
    Suite de pruebas para el registro de pacientes
    Técnicas aplicadas: Valores límite, particiones de equivalencia
    """

    def test_registro_exitoso_con_datos_validos(self, page: Page):
        """
        TC01: Registro exitoso con datos válidos
        Partición: Datos válidos
        """
        page.goto(APP_URL)

        # Llenar formulario con datos válidos
        page.fill("#patient-name", "Juan Pérez García")
        page.fill("#patient-email", "juan.perez@hospital.com")
        page.fill("#patient-phone", "3001234567")

        # Enviar formulario
        page.click("#submit-patient")

        # Verificar mensaje de éxito
        time.sleep(1)
        notification = page.locator("#notification-message")
        expect(notification).to_contain_text("Paciente registrado exitosamente")

        # Verificar que el paciente aparece en la lista
        expect(page.locator("text=Juan Pérez García")).to_be_visible()

    def test_email_invalido_sin_arroba(self, page: Page):
        """
        TC02: Validación de email sin @
        Partición: Email inválido (sin @)
        """
        page.goto(APP_URL)

        page.fill("#patient-name", "María López")
        page.fill("#patient-email", "marialopez.com")  # Email sin @
        page.fill("#patient-phone", "3009876543")

        page.click("#submit-patient")

        time.sleep(1)
        notification = page.locator("#notification-message")
        expect(notification).to_contain_text("Email inválido")

    def test_email_invalido_sin_dominio(self, page: Page):
        """
        TC03: Validación de email sin dominio
        """
        page.goto(APP_URL)

        page.fill("#patient-name", "María López")
        page.fill("#patient-email", "maria@")  # Email sin dominio
        page.fill("#patient-phone", "3009876543")

        page.click("#submit-patient")

        time.sleep(1)
        notification = page.locator("#notification-message")
        expect(notification).to_contain_text("Email inválido")

    def test_telefono_corto(self, page: Page):
        """
        TC04: Validación de teléfono con menos de 10 dígitos
        Valor límite inferior: 9 dígitos
        """
        page.goto(APP_URL)

        page.fill("#patient-name", "Carlos Ramírez")
        page.fill("#patient-email", "carlos@email.com")
        page.fill("#patient-phone", "123456789")  # Solo 9 dígitos

        page.click("#submit-patient")

        time.sleep(1)
        notification = page.locator("#notification-message")
        expect(notification).to_contain_text("Teléfono debe tener 10 dígitos")

    def test_telefono_largo(self, page: Page):
        """
        TC05: Validación de teléfono con más de 10 dígitos
        Valor límite superior: 11 dígitos
        """
        page.goto(APP_URL)

        page.fill("#patient-name", "Carlos Ramírez")
        page.fill("#patient-email", "carlos@email.com")
        page.fill("#patient-phone", "12345678901")  # 11 dígitos

        page.click("#submit-patient")

        time.sleep(1)
        notification = page.locator("#notification-message")
        expect(notification).to_contain_text("Teléfono debe tener 10 dígitos")


class TestAppointmentBooking:
    """
    Suite de pruebas para el agendamiento de citas
    """

    def registrar_paciente_helper(self, page: Page, name="Ana Torres",
                                  email="ana.torres@email.com", phone="3005551234"):
        """Helper para registrar un paciente"""
        page.goto(APP_URL)
        page.fill("#patient-name", name)
        page.fill("#patient-email", email)
        page.fill("#patient-phone", phone)
        page.click("#submit-patient")
        time.sleep(1)

    def test_flujo_completo_registro_y_cita(self, page: Page):
        """
        TC08: Flujo completo exitoso
        1. Registrar paciente
        2. Agendar cita
        3. Verificar que aparece en la lista
        """
        # Paso 1: Registrar paciente
        self.registrar_paciente_helper(page)

        # Paso 2: Ir a agendar cita
        page.click("#tab-appointment")
        time.sleep(0.5)

        # Seleccionar paciente
        page.select_option("#appointment-patient", label="Ana Torres")

        # Seleccionar doctor
        page.select_option("#appointment-doctor", "1")  # Dr. García

        # Seleccionar fecha (mañana)
        from datetime import datetime, timedelta
        tomorrow = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
        page.fill("#appointment-date", tomorrow)

        # Seleccionar hora
        page.select_option("#appointment-time", "09:00")

        # Confirmar cita
        page.click("#submit-appointment")

        time.sleep(1)

        # Verificar mensaje de éxito
        notification = page.locator("#notification-message")
        expect(notification).to_contain_text("Cita agendada exitosamente")

        # Verificar que la cita aparece
        time.sleep(0.5)
        expect(page.locator("text=Ana Torres")).to_be_visible()
        expect(page.locator("text=Dr. García")).to_be_visible()

    def test_agendar_sin_seleccionar_paciente(self, page: Page):
        """
        TC09: Validación de campos obligatorios - Sin paciente
        """
        self.registrar_paciente_helper(page)

        page.click("#tab-appointment")
        time.sleep(0.5)

        # No seleccionar paciente, solo doctor, fecha y hora
        page.select_option("#appointment-doctor", "1")

        from datetime import datetime, timedelta
        tomorrow = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
        page.fill("#appointment-date", tomorrow)
        page.select_option("#appointment-time", "10:00")

        page.click("#submit-appointment")

        time.sleep(1)
        notification = page.locator("#notification-message")
        expect(notification).to_contain_text("Todos los campos son obligatorios")

    def test_horario_ocupado(self, page: Page):
        """
        TC10: Intento de agendar cita en horario ya ocupado
        Caso crítico del negocio
        """
        from datetime import datetime, timedelta
        tomorrow = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")

        # Registrar primer paciente y agendar cita
        self.registrar_paciente_helper(page, "Pedro Sánchez", "pedro@email.com", "3001111111")

        page.click("#tab-appointment")
        time.sleep(0.5)

        page.select_option("#appointment-patient", label="Pedro Sánchez")
        page.select_option("#appointment-doctor", "2")  # Dra. Martínez
        page.fill("#appointment-date", tomorrow)
        page.select_option("#appointment-time", "14:00")
        page.click("#submit-appointment")

        time.sleep(1)

        # Registrar segundo paciente
        page.click("#tab-register")
        time.sleep(0.5)

        page.fill("#patient-name", "Laura Gómez")
        page.fill("#patient-email", "laura@email.com")
        page.fill("#patient-phone", "3002222222")
        page.click("#submit-patient")

        time.sleep(1)

        # Intentar agendar en el mismo horario
        page.click("#tab-appointment")
        time.sleep(0.5)

        page.select_option("#appointment-patient", label="Laura Gómez")
        page.select_option("#appointment-doctor", "2")  # Misma doctora
        page.fill("#appointment-date", tomorrow)  # Misma fecha
        page.select_option("#appointment-time", "14:00")  # Misma hora
        page.click("#submit-appointment")

        time.sleep(1)

        # Verificar mensaje de error
        notification = page.locator("#notification-message")
        expect(notification).to_contain_text("El doctor ya tiene una cita en ese horario")


class TestAppointmentCancellation:
    """
    Suite de pruebas para cancelación de citas
    """

    def crear_cita_helper(self, page: Page):
        """Helper para crear una cita de prueba"""
        # Registrar paciente
        page.goto(APP_URL)
        page.fill("#patient-name", "Roberto Silva")
        page.fill("#patient-email", "roberto@email.com")
        page.fill("#patient-phone", "3003333333")
        page.click("#submit-patient")
        time.sleep(1)

        # Agendar cita
        page.click("#tab-appointment")
        time.sleep(0.5)

        page.select_option("#appointment-patient", label="Roberto Silva")
        page.select_option("#appointment-doctor", "3")

        from datetime import datetime, timedelta
        tomorrow = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
        page.fill("#appointment-date", tomorrow)
        page.select_option("#appointment-time", "15:00")
        page.click("#submit-appointment")
        time.sleep(1)

    def test_cancelar_cita_exitosamente(self, page: Page):
        """
        TC11: Cancelación exitosa de cita
        """
        self.crear_cita_helper(page)

        # Ya estamos en la pestaña de citas
        expect(page.locator("#appointments-list")).to_be_visible()

        # Verificar que la cita está agendada
        expect(page.locator("text=Agendada").first).to_be_visible()

        # Cancelar la cita
        cancel_button = page.locator("[data-cancel-appointment]").first
        cancel_button.click()

        time.sleep(1)

        # Verificar mensaje de éxito
        notification = page.locator("#notification-message")
        expect(notification).to_contain_text("Cita cancelada exitosamente")

        # Verificar que el estado cambió
        expect(page.locator("text=Cancelada").first).to_be_visible()

    def test_verificar_cita_cancelada_no_se_puede_volver_a_cancelar(self, page: Page):
        """
        TC12: Verificar que una cita cancelada no muestra botón de cancelar
        """
        self.crear_cita_helper(page)

        # Cancelar la cita
        page.locator("[data-cancel-appointment]").first.click()
        time.sleep(1)

        # Verificar que no hay botones de cancelar visibles
        cancel_buttons = page.locator("[data-cancel-appointment]")
        expect(cancel_buttons).to_have_count(0)


class TestEdgeCases:
    """
    Suite de pruebas para casos extremos y valores límite
    """

    def test_nombre_muy_largo(self, page: Page):
        """
        TC13: Nombre con longitud máxima
        """
        page.goto(APP_URL)

        # Nombre de 100 caracteres
        long_name = "A" * 100
        page.fill("#patient-name", long_name)
        page.fill("#patient-email", "test@test.com")
        page.fill("#patient-phone", "3001234567")

        page.click("#submit-patient")

        time.sleep(1)
        notification = page.locator("#notification-message")
        expect(notification).to_contain_text("Paciente registrado exitosamente")

    def test_email_con_multiples_puntos(self, page: Page):
        """
        TC14: Email válido con formato complejo
        """
        page.goto(APP_URL)

        page.fill("#patient-name", "Test Usuario")
        page.fill("#patient-email", "test.usuario.prueba@hospital.salud.com")
        page.fill("#patient-phone", "3001234567")

        page.click("#submit-patient")

        time.sleep(1)
        notification = page.locator("#notification-message")
        expect(notification).to_contain_text("Paciente registrado exitosamente")