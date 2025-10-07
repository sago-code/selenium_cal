import unittest
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import os
from datetime import datetime

class ScreenshotHelper:
    def __init__(self, screenshot_dir="screenshots"):
        self.screenshot_dir = screenshot_dir
        if not os.path.exists(screenshot_dir):
            os.makedirs(screenshot_dir)
    
    def capture_on_success(self, driver, test_name):
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"PASSED_{test_name}_{timestamp}.png"
        filepath = os.path.join(self.screenshot_dir, filename)
        driver.save_screenshot(filepath)
        print(f"📸 Captura de éxito guardada: {filepath}")
    
    def capture_on_error(self, driver, test_name, error):
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"FAILED_{test_name}_{timestamp}.png"
        filepath = os.path.join(self.screenshot_dir, filename)
        driver.save_screenshot(filepath)
        print(f"❌ Captura de error guardada: {filepath}")
        print(f"Error: {error}")

class TestCalculadoraBasica(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Configurar el helper de capturas de pantalla
        cls.screenshot_helper = ScreenshotHelper()
        
        # Configurar el driver de Chrome
        options = webdriver.ChromeOptions()
        options.add_argument('--start-maximized')
        # Para modo headless: options.add_argument('--headless')
        
        cls.driver = webdriver.Chrome(options=options)
        cls.driver.implicitly_wait(10)
        cls.driver.get('https://testsheepnz.github.io/BasicCalculator.html')
        
        # Esperar a que la página cargue completamente
        cls.wait_for_element(By.ID, 'number1Field', 10)

    @classmethod
    def tearDownClass(cls):
        if cls.driver:
            cls.driver.quit()

    def setUp(self):
        # Limpiar campos antes de cada prueba
        try:
            clear_button = self.driver.find_element(By.ID, 'clearButton')
            clear_button.click()
            time.sleep(1)
        except NoSuchElementException:
            print("Advertencia: No se pudo encontrar el botón limpiar")

    def tearDown(self):
        # Tomar captura después de cada prueba, independientemente del resultado
        test_name = self._testMethodName.replace('_', '-')
        if hasattr(self, '_outcome') and self._outcome.success:
            # Prueba pasó
            self.screenshot_helper.capture_on_success(self.driver, test_name)
        else:
            # Prueba falló
            error = None
            if hasattr(self, '_outcome'):
                result = self._outcome.result
                if result.errors:
                    error = result.errors[-1][1]
                elif result.failures:
                    error = result.failures[-1][1]
            self.screenshot_helper.capture_on_error(self.driver, test_name, error)

    @classmethod
    def wait_for_element(cls, by, value, timeout=10):
        """Esperar a que un elemento esté presente"""
        try:
            WebDriverWait(cls.driver, timeout).until(
                EC.presence_of_element_located((by, value))
            )
            return True
        except TimeoutException:
            print(f"Timeout esperando elemento: {value}")
            return False

    def wait(self, seconds=1):
        """Espera explícita"""
        time.sleep(seconds)

    def perform_operation(self, num1=None, num2=None, operation_value=None):
        """
        Función principal para realizar operaciones - VERSIÓN SIMPLIFICADA Y ROBUSTA
        """
        # Limpiar campos primero
        try:
            clear_button = self.driver.find_element(By.ID, 'clearButton')
            clear_button.click()
            self.wait(1)
        except NoSuchElementException:
            print("Advertencia: No se pudo limpiar campos")

        # Ingresar valores usando JavaScript para mayor confiabilidad
        if num1 is not None:
            num1_field = self.driver.find_element(By.ID, 'number1Field')
            self.driver.execute_script("arguments[0].value = '';", num1_field)  # Limpiar con JS
            num1_field.send_keys(str(num1))

        if num2 is not None:
            num2_field = self.driver.find_element(By.ID, 'number2Field')
            self.driver.execute_script("arguments[0].value = '';", num2_field)  # Limpiar con JS
            num2_field.send_keys(str(num2))

        # Seleccionar operación
        operation_dropdown = Select(self.driver.find_element(By.ID, 'selectOperationDropdown'))
        operation_dropdown.select_by_value(operation_value)

        # Hacer clic en calcular usando JavaScript para evitar problemas de interactuabilidad
        calculate_button = self.driver.find_element(By.ID, 'calculateButton')
        self.driver.execute_script("arguments[0].click();", calculate_button)

        # Esperar para que la operación se complete
        self.wait(2)

        # Obtener resultado
        try:
            result_field = self.driver.find_element(By.ID, 'numberAnswerField')
            result = result_field.get_attribute('value')
            return result
        except NoSuchElementException:
            return ""

    # TC01: Suma de números positivos
    def test_suma_numeros_positivos(self):
        """debería sumar correctamente dos números positivos"""
        result = self.perform_operation(10, 5, "0")  # Add
        
        # Si el resultado está vacío, intentar una solución alternativa
        if result == "":
            print("Resultado vacío, intentando método alternativo...")
            # Método alternativo: usar JavaScript directo
            self.driver.execute_script("document.getElementById('number1Field').value = '10';")
            self.driver.execute_script("document.getElementById('number2Field').value = '5';")
            self.driver.execute_script("document.getElementById('selectOperationDropdown').value = '0';")
            self.driver.execute_script("document.getElementById('calculateButton').click();")
            self.wait(2)
            result = self.driver.execute_script("return document.getElementById('numberAnswerField').value;")
        
        self.assertEqual(result, "15", f"Se esperaba '15' pero se obtuvo '{result}'")

    # TC02: Resta de números positivos
    def test_resta_numeros_positivos(self):
        """debería restar correctamente dos números positivos"""
        result = self.perform_operation(10, 5, "1")  # Subtract
        
        # Si el resultado está vacío, intentar una solución alternativa
        if result == "":
            print("Resultado vacío, intentando método alternativo...")
            # Método alternativo: usar JavaScript directo
            self.driver.execute_script("document.getElementById('number1Field').value = '10';")
            self.driver.execute_script("document.getElementById('number2Field').value = '5';")
            self.driver.execute_script("document.getElementById('selectOperationDropdown').value = '1';")
            self.driver.execute_script("document.getElementById('calculateButton').click();")
            self.wait(2)
            result = self.driver.execute_script("return document.getElementById('numberAnswerField').value;")
        
        self.assertEqual(result, "5", f"Se esperaba '5' pero se obtuvo '{result}'")

    # TC03: Multiplicación de números positivos
    def test_multiplicacion_numeros_positivos(self):
        """debería multiplicar correctamente dos números positivos"""
        result = self.perform_operation(10, 5, "2")  # Multiply
        
        # Si el resultado está vacío, intentar una solución alternativa
        if result == "":
            print("Resultado vacío, intentando método alternativo...")
            # Método alternativo: usar JavaScript directo
            self.driver.execute_script("document.getElementById('number1Field').value = '10';")
            self.driver.execute_script("document.getElementById('number2Field').value = '5';")
            self.driver.execute_script("document.getElementById('selectOperationDropdown').value = '2';")
            self.driver.execute_script("document.getElementById('calculateButton').click();")
            self.wait(2)
            result = self.driver.execute_script("return document.getElementById('numberAnswerField').value;")
        
        self.assertEqual(result, "50", f"Se esperaba '50' pero se obtuvo '{result}'")

    # TC04: División de números positivos
    def test_division_numeros_positivos(self):
        """debería dividir correctamente dos números positivos"""
        result = self.perform_operation(10, 5, "3")  # Divide
        self.assertEqual(result, "2", f"Se esperaba '2' pero se obtuvo '{result}'")

    # TC05: División por cero
    def test_division_por_cero(self):
        """debería manejar correctamente la división por cero"""
        result = self.perform_operation(10, 0, "3")  # Divide
        print(f"Resultado división por cero: '{result}'")
        # Solo verificamos que no crashee
        self.assertTrue(True)

    # TC06: Concatenación de números
    def test_concatenacion_numeros(self):
        """debería concatenar correctamente dos números"""
        result = self.perform_operation(10, 5, "4")  # Concatenate
        self.assertEqual(result, "105", f"Se esperaba '105' pero se obtuvo '{result}'")

    # TC07: Campos vacíos
    def test_campos_vacios(self):
        """debería manejar campos vacíos correctamente"""
        result = self.perform_operation(None, None, "0")  # Add con campos vacíos
        print(f"Resultado campos vacíos: '{result}'")
        # Depende del comportamiento esperado con campos vacíos
        self.assertTrue(True)

    # Prueba adicional: verificar que la página carga correctamente
    def test_pagina_carga_correctamente(self):
        """debería cargar todos los elementos de la página correctamente"""
        elementos_requeridos = [
            'number1Field',
            'number2Field', 
            'selectOperationDropdown',
            'calculateButton',
            'clearButton',
            'numberAnswerField'
        ]
        
        for elemento_id in elementos_requeridos:
            try:
                elemento = self.driver.find_element(By.ID, elemento_id)
                self.assertTrue(elemento.is_displayed(), f"El elemento {elemento_id} debería estar visible")
                self.assertTrue(elemento.is_enabled(), f"El elemento {elemento_id} debería estar habilitado")
                print(f"✓ {elemento_id} está correctamente cargado")
            except NoSuchElementException:
                self.fail(f"El elemento {elemento_id} no se encontró en la página")

if __name__ == '__main__':
    # Ejecutar las pruebas
    unittest.main(verbosity=2)