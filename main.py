import datetime
from abc import ABC, abstractmethod

# =====================================================================
# 1. ARCHIVO DE LOGS (Registro de eventos y errores) [cite: 87, 92, 105]
# =====================================================================
def registrar_log(tipo: str, mensaje: str):
    """Escribe errores y eventos en un archivo de texto sin romper el flujo."""
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open("registro_eventos.log", "a", encoding="utf-8") as archivo:
        archivo.write(f"[{timestamp}] [{tipo}] {mensaje}\n")

# =====================================================================
# 2. EXCEPCIONES PERSONALIZADAS [cite: 91]
# =====================================================================
class SoftwareFJException(Exception):
    """Excepción base para la empresa Software FJ."""
    pass

class ReservaInvalidaError(SoftwareFJException):
    """Lanzada cuando una reserva no cumple las reglas de negocio."""
    pass

class ServicioNoDisponibleError(SoftwareFJException):
    """Lanzada si el servicio solicitado está inactivo."""
    pass

# =====================================================================
# 3. CLASES ABSTRACTAS Y ENCAPSULAMIENTO [cite: 85, 86, 95, 96]
# =====================================================================
class EntidadSistema(ABC):
    """Clase abstracta que representa entidades generales[cite: 95]."""
    def __init__(self, identificador: str):
        self._identificador = identificador

    @abstractmethod
    def obtener_detalles(self) -> str:
        pass

class Cliente(EntidadSistema):
    """Clase Cliente con validaciones robustas y encapsulación[cite: 96]."""
    def __init__(self, cedula: str, nombre: str, correo: str):
        super().__init__(cedula)
        # Validaciones estrictas de datos [cite: 86, 96]
        if not cedula or not nombre:
            raise ValueError("La cédula y el nombre no pueden estar vacíos[cite: 93].")
        if "@" not in correo:
            raise ValueError(f"El correo '{correo}' no tiene un formato válido[cite: 93].")
        
        # Atributos privados (Encapsulación avanzada) [cite: 85]
        self.__nombre = nombre
        self.__correo = correo

    @property
    def cedula(self): return self._identificador
    @property
    def nombre(self): return self.__nombre

    def obtener_detalles(self) -> str:
        return f"Cliente: {self.__nombre} (C.C: {self.cedula})"

# =====================================================================
# 4. HERENCIA Y POLIMORFISMO (3 Servicios Especializados) [cite: 84, 97, 98]
# =====================================================================
class Servicio(ABC):
    """Clase abstracta Servicio[cite: 97]."""
    def __init__(self, id_servicio: str, nombre_servicio: str, precio_base: float):
        self.id_servicio = id_servicio
        self.nombre_servicio = nombre_servicio
        if precio_base < 0:
            raise ValueError("El precio base no puede ser negativo[cite: 93].")
        self.precio_base = precio_base
        self.disponible = True  # Estado del servicio

    @abstractmethod
    def calcular_costo(self, horas: int) -> float:
        """Método abstracto para el polimorfismo[cite: 85, 98]."""
        pass

# --- Servicio 1: Reserva de Salas [cite: 84, 98] ---
class ReservaSala(Servicio):
    def calcular_costo(self, horas: int) -> float:
        # Aplica descuento si se reserva más de 5 horas
        descuento = 0.9 if horas > 5 else 1.0
        return self.precio_base * horas * descuento

# --- Servicio 2: Alquiler de Equipos [cite: 84, 98] ---
class AlquilerEquipo(Servicio):
    def calcular_costo(self, horas: int) -> float:
        # Añade un cobro por mantenimiento logístico
        cargo_mantenimiento = 15000.0
        return (self.precio_base * horas) + cargo_mantenimiento

# --- Servicio 3: Asesorías Especializadas (Método Sobrecargado) [cite: 84, 98, 100] ---
class AsesoriaEspecializada(Servicio):
    def calcular_costo(self, horas: int, nivel_consultor: str = "Junior") -> float:
        """Simulación de sobrecarga de métodos mediante parámetros opcionales[cite: 86, 100]."""
        factor = 1.5 if nivel_consultor == "Senior" else 1.0
        return (self.precio_base * horas) * factor

# =====================================================================
# 5. CLASE RESERVA Y MANEJO DE EXCEPCIONES AVANZADO [cite: 91, 99]
# =====================================================================
class Reserva:
    """Clase Reserva que integra cliente, servicio, duración y estado[cite: 99]."""
    def __init__(self, cliente: Cliente, servicio: Servicio, duracion_horas: int):
        self.cliente = cliente
        self.servicio = servicio
        
        # Validaciones con excepciones controladas [cite: 91, 106]
        if duracion_horas <= 0:
            raise ReservaInvalidaError("La duración de la reserva debe ser de al menos 1 hora[cite: 93].")
        if not servicio.disponible:
            raise ServicioNoDisponibleError(f"El servicio '{servicio.nombre_servicio}' no está disponible[cite: 93].")
            
        self.duracion_horas = duracion_horas
        self.estado = "Pendiente"

    def procesar_reserva(self):
        """Implementa bloques try/except/else/finally y encadenamiento[cite: 91, 99]."""
        print(f"Procesando reserva de {self.servicio.nombre_servicio} para {self.cliente.nombre}...")
        try:
            # Cálculo del costo usando polimorfismo [cite: 85, 98]
            if isinstance(self.servicio, AsesoriaEspecializada):
                total = self.servicio.calcular_costo(self.duracion_horas, "Senior")
            else:
                total = self.servicio.calcular_costo(self.duracion_horas)
                
            if total <= 0:
                raise ArithmeticError("Cálculo inconsistente en el costo[cite: 93].")
                
        except ArithmeticError as e:
            # Encadenamiento de excepciones (raise ... from) [cite: 91]
            self.estado = "Fallido" [cite: 99]
            registrar_log("ERROR_CALCULO", f"Error matemático en reserva: {str(e)} [cite: 92]")
            raise ReservaInvalidaError("No se procesó por inconsistencia en costos[cite: 93].") from e
            
        except Exception as e:
            self.estado = "Fallido" [cite: 99]
            registrar_log("ERROR_DESCONOCIDO", str(e)) [cite: 92]
            
        else:
            # Se ejecuta SOLO si el bloque try no generó errores [cite: 91]
            self.estado = "Confirmada" [cite: 99]
            print(f"✅ ¡Reserva Confirmada! Total a pagar: ${total:.2f} [cite: 99]")
            registrar_log("INFO", f"Reserva exitosa: {self.cliente.nombre} - {self.servicio.nombre_servicio} [cite: 92]")
            
        finally:
            # Se ejecuta siempre para garantizar la estabilidad [cite: 85, 91]
            print(f"-> Fin del proceso. Estado final de la reserva: {self.estado}\n")

# =====================================================================
# 6. SIMULACIÓN DE 10 OPERACIONES COMPLETAS (Mesa de pruebas) [cite: 106]
# =====================================================================
if __name__ == "__main__":
    print("=========================================================")
    print("      SOFTWARE FJ - CONTROL DE GESTIÓN Y RESERVAS        ")
    print("=========================================================\n")

    # Instancias base de servicios [cite: 84]
    sala_premium = ReservaSala("S01", "Sala de Juntas Ejecutiva", 60000.0)
    computadores = AlquilerEquipo("E01", "Laptops para Desarrollo", 25000.0)
    consultoria = AsesoriaEspecializada("A01", "Consultoría en Ciberseguridad", 150000.0)
    
    # Servicio inactivo para probar fallos controlados [cite: 106]
    sala_mantenimiento = ReservaSala("S02", "Sala de Conferencias B", 35000.0)
    sala_mantenimiento.disponible = False

    # Definición de las 10 operaciones exigidas (Válidas e Inválidas) [cite: 106]
    operaciones = [
        # Op 1: Registro de Cliente Válido [cite: 106]
        ("REG_CLIENTE", "1011", "Carlos Mendoza", "carlos@mail.com"),
        # Op 2: Registro de Cliente Inválido (Correo sin @) [cite: 106]
        ("REG_CLIENTE", "1022", "Ana Gómez", "anagomez.mail.com"),
        # Op 3: Registro de Cliente Inválido (Nombre/Cédula vacíos) [cite: 106]
        ("REG_CLIENTE", "", "Pedro Infante", "pedro@mail.com"),
        # Op 4: Creación de Servicio con costo negativo (Invalido) [cite: 106]
        ("CREAR_SERVICIO", "S03", "Sala de Cómputo", -5000.0),
        # Op 5: Reserva Correcta (Sala Premium - Uso de descuento) [cite: 106]
        ("CREAR_RESERVA", "1011", "Carlos Mendoza", "carlos@mail.com", sala_premium, 6),
        # Op 6: Reserva Correcta (Alquiler Equipos - Cargo fijo) [cite: 106]
        ("CREAR_RESERVA", "1011", "Carlos Mendoza", "carlos@mail.com", computadores, 3),
        # Op 7: Reserva Fallida (Servicio no disponible) [cite: 106]
        ("CREAR_RESERVA", "1011", "Carlos Mendoza", "carlos@mail.com", sala_mantenimiento, 4),
        # Op 8: Reserva Fallida (Horas negativas) [cite: 106]
        ("CREAR_RESERVA", "1011", "Carlos Mendoza", "carlos@mail.com", consultoria, -5),
        # Op 9: Reserva Correcta (Asesoría Especializada - Consultor Senior) [cite: 106]
        ("CREAR_RESERVA", "1033", "Laura Beltrán", "laura@mail.com", consultoria, 2),
        # Op 10: Reserva Fallida (Estructura de cliente rota) [cite: 106]
        ("CREAR_RESERVA", "", "Fallo Seguro", "error@mail.com", sala_premium, 2)
    ]

    # Ejecución en bucle continuo para probar la estabilidad [cite: 85, 106]
    for i, op in enumerate(operaciones, start=1):
        print(f"--- OPERACIÓN {i}: [{op[0]}] ---")
        try:
            if op[0] == "REG_CLIENTE":
                cli = Cliente(op[1], op[2], op[3])
                print(f"✅ {cli.obtener_detalles()}")
                registrar_log("INFO", f"Cliente creado: {op[2]} [cite: 92]")
                
            elif op[0] == "CREAR_SERVICIO":
                srv = ReservaSala(op[1], op[2], op[3])
                print(f"✅ Servicio creado: {srv.nombre_servicio}")
                
            elif op[0] == "CREAR_RESERVA":
                cli = Cliente(op[1], op[2], op[3])
                res = Reserva(cli, op[4], op[5])
                res.procesar_reserva()
                
        except (ValueError, SoftwareFJException, ReservaInvalidaError, ServicioNoDisponibleError) as err:
            # Captura el error y mantiene vivo el sistema sin cerrarse abruptamente [cite: 85, 92]
            print(f"❌ CONTROLADO: {err}")
            registrar_log("EXCEPCION_SIMULADA", f"Op {i} falló por: {str(err)} [cite: 92]")
        print("-" * 50)

    print("\n=== ¡SIMULACIÓN TERMINADA CON ÉXITO! ===")
    print("El sistema no colapsó ante ningún fallo[cite: 85, 106].")
    print("Revisa el archivo 'registro_eventos.log' generado en tu carpeta[cite: 105].")