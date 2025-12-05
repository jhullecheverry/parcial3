"""
Configuración global de pytest para las pruebas E2E
"""

import pytest
from playwright.sync_api import Browser, BrowserContext, Page
import subprocess
import time
import os

# Variable global para el proceso del servidor
flask_process = None


@pytest.fixture(scope="session", autouse=True)
def start_flask_server():
    """Inicia el servidor Flask antes de las pruebas"""
    global flask_process

    print("\n🚀 Iniciando servidor Flask...")

    # Cambiar al directorio backend
    backend_dir = os.path.join(os.path.dirname(__file__), '..', 'backend')

    # Iniciar Flask
    flask_process = subprocess.Popen(
        ['python', 'app.py'],
        cwd=backend_dir,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )

    # Esperar a que el servidor esté listo
    time.sleep(3)

    print("✅ Servidor Flask iniciado\n")

    yield

    # Detener el servidor al finalizar
    print("\n🛑 Deteniendo servidor Flask...")
    if flask_process:
        flask_process.terminate()
        flask_process.wait()
    print("✅ Servidor detenido\n")


@pytest.fixture(scope="function")
def context(browser: Browser) -> BrowserContext:
    """Crea un contexto de navegador para cada test"""
    context = browser.new_context(
        viewport={"width": 1920, "height": 1080},
        locale="es-ES",
        timezone_id="America/Bogota"
    )
    yield context
    context.close()


@pytest.fixture(scope="function")
def page(context: BrowserContext) -> Page:
    """Crea una página para cada test"""
    page = context.new_page()
    yield page
    page.close()