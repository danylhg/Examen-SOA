import logging
from spyne import Application, rpc, ServiceBase, Unicode, Integer, Array, ComplexModel
from spyne.protocol.soap import Soap11
from spyne.server.wsgi import WsgiApplication
from wsgiref.simple_server import make_server
from wsgiref.util import setup_testing_defaults
import mysql.connector

# ======================================
# LOGGING
# ======================================
logging.basicConfig(level=logging.INFO)
log = logging.getLogger("SOAP-Estudiantes")

# ======================================
# CONFIGURACIÓN DE LA BD
# ======================================
DB = {
    "host": "localhost",
    "user": "root",
    "password": "lagas*250803",   # cámbialo si tu contraseña es distinta
    "database": "uva_soa",
}

# ======================================
# MODELO XML DEL ESTUDIANTE
# ======================================
class EstudianteModel(ComplexModel):
    id_estudiante = Integer
    matricula = Unicode
    nombre = Unicode
    apellido = Unicode
    correo = Unicode
    carrera = Unicode

# ======================================
# SERVICIO SOAP
# ======================================
class EstudiantesSOAP(ServiceBase):

    # -------- CREATE ----------
    @rpc(Unicode, Unicode, Unicode, Unicode, Unicode, _returns=Unicode)
    def registrar_estudiante(ctx, matricula, nombre, apellido, correo, carrera):
        """
        Registra un nuevo estudiante.
        """
        conn = None
        cursor = None
        try:
            conn = mysql.connector.connect(**DB)
            cursor = conn.cursor()

            sql = """
                INSERT INTO estudiantes (matricula, nombre, apellido, correo, carrera)
                VALUES (%s, %s, %s, %s, %s)
            """
            cursor.execute(sql, (matricula, nombre, apellido, correo, carrera))
            conn.commit()

            log.info("Estudiante registrado: %s - %s", matricula, nombre)
            return f"✔ Registro exitoso del estudiante {nombre}"

        except mysql.connector.Error as e:
            log.error("Error SQL en registrar_estudiante: %s", e)
            return f"✖ Error en la base de datos: {e}"

        finally:
            try:
                if cursor:
                    cursor.close()
                if conn and conn.is_connected():
                    conn.close()
            except:
                pass

    # -------- READ: LISTAR TODOS ----------
    @rpc(_returns=Array(EstudianteModel))
    def listar_estudiantes(ctx):
        """
        Devuelve todos los estudiantes.
        """
        lista = []
        conn = None
        cursor = None

        try:
            conn = mysql.connector.connect(**DB)
            cursor = conn.cursor()

            cursor.execute("""
                SELECT id_estudiante, matricula, nombre, apellido, correo, carrera
                FROM estudiantes
            """)

            for row in cursor.fetchall():
                est = EstudianteModel()
                est.id_estudiante = row[0]
                est.matricula = row[1]
                est.nombre = row[2]
                est.apellido = row[3]
                est.correo = row[4]
                est.carrera = row[5]
                lista.append(est)

            log.info("Se devolvieron %d estudiante(s)", len(lista))
            return lista

        except mysql.connector.Error as e:
            log.error("Error SQL en listar_estudiantes: %s", e)
            return []

        finally:
            try:
                if cursor:
                    cursor.close()
                if conn and conn.is_connected():
                    conn.close()
            except:
                pass

    # -------- READ: CONSULTAR POR MATRÍCULA ----------
    @rpc(Unicode, _returns=EstudianteModel)
    def consultar_por_matricula(ctx, matricula):
        """
        Busca un estudiante por su matrícula.
        """
        conn = None
        cursor = None

        try:
            conn = mysql.connector.connect(**DB)
            cursor = conn.cursor()

            cursor.execute("""
                SELECT id_estudiante, matricula, nombre, apellido, correo, carrera
                FROM estudiantes
                WHERE matricula = %s
            """, (matricula,))

            row = cursor.fetchone()

            if row is None:
                log.info("No se encontró estudiante con matrícula %s", matricula)
                return None

            est = EstudianteModel()
            est.id_estudiante = row[0]
            est.matricula = row[1]
            est.nombre = row[2]
            est.apellido = row[3]
            est.correo = row[4]
            est.carrera = row[5]

            log.info("Estudiante encontrado: matrícula %s - %s", matricula, est.nombre)
            return est

        except mysql.connector.Error as e:
            log.error("Error SQL en consultar_por_matricula: %s", e)
            return None

        finally:
            try:
                if cursor:
                    cursor.close()
                if conn and conn.is_connected():
                    conn.close()
            except:
                pass

    # -------- UPDATE: EDITAR ESTUDIANTE ----------
    @rpc(
        Unicode,  # matricula_actual
        Unicode,  # nueva_matricula
        Unicode,  # nombre
        Unicode,  # apellido
        Unicode,  # correo
        Unicode,  # carrera
        _returns=Unicode
    )
    def editar_estudiante(ctx, matricula_actual, nueva_matricula, nombre, apellido, correo, carrera):
        """
        Edita un estudiante usando la matrícula actual.
        """
        conn = None
        cursor = None

        try:
            conn = mysql.connector.connect(**DB)
            cursor = conn.cursor()

            # Verificar que existe
            cursor.execute("SELECT id_estudiante FROM estudiantes WHERE matricula = %s", (matricula_actual,))
            row = cursor.fetchone()

            if row is None:
                log.info("No se encontró estudiante con matrícula %s para editar", matricula_actual)
                return f"✖ No existe estudiante con matrícula {matricula_actual}"

            sql = """
                UPDATE estudiantes
                SET matricula = %s,
                    nombre = %s,
                    apellido = %s,
                    correo = %s,
                    carrera = %s
                WHERE matricula = %s
            """
            cursor.execute(sql, (nueva_matricula, nombre, apellido, correo, carrera, matricula_actual))
            conn.commit()

            log.info("Estudiante actualizado: %s → %s", matricula_actual, nueva_matricula)
            return f"✔ Estudiante con matrícula {matricula_actual} actualizado correctamente."

        except mysql.connector.Error as e:
            log.error("Error SQL en editar_estudiante: %s", e)
            return f"✖ Error al editar: {e}"

        finally:
            try:
                if cursor:
                    cursor.close()
                if conn and conn.is_connected():
                    conn.close()
            except:
                pass

# ======================================
# APLICACIÓN SOAP
# ======================================
soap_app = Application(
    [EstudiantesSOAP],
    tns="mx.uva.estudiantes.soap",
    in_protocol=Soap11(validator="lxml"),
    out_protocol=Soap11(),
)

# ======================================
# MIDDLEWARE CORS PARA PERMITIR PETICIONES DESDE EL FRONT (8080)
# ======================================
def cors_middleware(app):
    def wrapper(environ, start_response):
        setup_testing_defaults(environ)

        def custom_start_response(status, headers, exc_info=None):
            headers.append(("Access-Control-Allow-Origin", "*"))
            headers.append(("Access-Control-Allow-Methods", "POST, GET, OPTIONS"))
            headers.append(("Access-Control-Allow-Headers", "Content-Type, SOAPAction"))
            return start_response(status, headers, exc_info)

        # Preflight de CORS
        if environ.get("REQUEST_METHOD", "") == "OPTIONS":
            custom_start_response("200 OK", [])
            return [b""]

        return app(environ, custom_start_response)

    return wrapper

wsgi_app = cors_middleware(WsgiApplication(soap_app))

# ======================================
# SERVIDOR
# ======================================
if __name__ == "__main__":
    puerto = 8000
    print(f"🚀 Servicio SOAP escuchando en: http://127.0.0.1:{puerto}")
    print(f"📄 WSDL: http://127.0.0.1:{puerto}/?wsdl")

    server = make_server("127.0.0.1", puerto, wsgi_app)
    server.serve_forever()
