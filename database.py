import sqlite3
from datetime import datetime
from models import Usuario, Destino, PaqueteTuristico
from security import Seguridad


class GestorBaseDatos:
    def __init__(self, db_name: str = "viajes_aventura.db"):
        self.db_name = db_name
        self.inicializar_tablas()

    def conectar(self):
        conn = sqlite3.connect(self.db_name)
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    def inicializar_tablas(self):
        with self.conectar() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS usuarios (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombre TEXT NOT NULL,
                    email TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL,
                    rol TEXT NOT NULL CHECK(rol IN ('ADMIN', 'CLIENTE'))
                )
            ''')
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS destinos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombre TEXT NOT NULL,
                    descripcion TEXT NOT NULL,
                    actividades TEXT NOT NULL,
                    costo REAL NOT NULL CHECK(costo >= 0)
                )
            ''')
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS paquetes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombre TEXT NOT NULL,
                    fecha_inicio TEXT NOT NULL,
                    fecha_fin TEXT NOT NULL,
                    cupos INTEGER NOT NULL CHECK(cupos >= 0),
                    precio_total REAL NOT NULL CHECK(precio_total >= 0)
                )
            ''')
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS paquete_destinos (
                    paquete_id INTEGER,
                    destino_id INTEGER,
                    PRIMARY KEY (paquete_id, destino_id),
                    FOREIGN KEY (paquete_id) REFERENCES paquetes(id) ON DELETE CASCADE,
                    FOREIGN KEY (destino_id) REFERENCES destinos(id) ON DELETE CASCADE
                )
            ''')
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS reservas (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    usuario_id INTEGER NOT NULL,
                    paquete_id INTEGER NOT NULL,
                    fecha_reserva TEXT NOT NULL,
                    estado TEXT NOT NULL,
                    FOREIGN KEY (usuario_id) REFERENCES usuarios(id),
                    FOREIGN KEY (paquete_id) REFERENCES paquetes(id)
                )
            ''')
            # Usuario administrador inicial por defecto
            cursor.execute("SELECT id FROM usuarios WHERE email = ?", ("admin@viajesaventura.cl",))
            if not cursor.fetchone():
                pw_hash = Seguridad.hashear_password("Admin1234!")
                cursor.execute(
                    "INSERT INTO usuarios (nombre, email, password_hash, rol) VALUES (?, ?, ?, ?)",
                    ("Administrador", "admin@viajesaventura.cl", pw_hash, "ADMIN")
                )
            conn.commit()

    # ==========================================
    # USUARIOS Y AUTENTICACIÓN
    # ==========================================
    def registrar_usuario(self, nombre: str, email: str, password: str, rol: str = "CLIENTE") -> tuple[bool, str]:
        if not nombre.strip():
            return False, "El nombre no puede estar vacío."
        if not Seguridad.validar_email(email):
            return False, "Formato de correo electrónico inválido."
        if len(password) < 6:
            return False, "La contraseña debe tener al menos 6 caracteres."

        pw_hash = Seguridad.hashear_password(password)
        try:
            with self.conectar() as conn:
                conn.execute(
                    "INSERT INTO usuarios (nombre, email, password_hash, rol) VALUES (?, ?, ?, ?)",
                    (nombre.strip(), email.strip().lower(), pw_hash, rol)
                )
            return True, "Usuario registrado correctamente."
        except sqlite3.IntegrityError:
            return False, "El correo electrónico ya se encuentra registrado."

    def autenticar_usuario(self, email: str, password: str) -> Usuario | None:
        with self.conectar() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id, nombre, email, password_hash, rol FROM usuarios WHERE email = ?",
                (email.strip().lower(),)
            )
            fila = cursor.fetchone()

        if fila and Seguridad.verificar_password(password, fila[3]):
            return Usuario(fila[0], fila[1], fila[2], fila[4])
        return None

    # ==========================================
    # CRUD DESTINOS
    # ==========================================
    def crear_destino(self, nombre: str, descripcion: str, actividades: str, costo: float) -> tuple[bool, str]:
        if not nombre.strip() or not descripcion.strip() or not actividades.strip():
            return False, "Todos los campos de texto son obligatorios."
        if costo < 0:
            return False, "El costo no puede ser negativo."

        with self.conectar() as conn:
            conn.execute(
                "INSERT INTO destinos (nombre, descripcion, actividades, costo) VALUES (?, ?, ?, ?)",
                (nombre.strip(), descripcion.strip(), actividades.strip(), costo)
            )
        return True, "Destino registrado con éxito."

    def obtener_destinos(self) -> list[Destino]:
        with self.conectar() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id, nombre, descripcion, actividades, costo FROM destinos")
            filas = cursor.fetchall()
        return [Destino(f[0], f[1], f[2], f[3], f[4]) for f in filas]

    def modificar_destino(self, id_destino: int, nombre: str, descripcion: str, actividades: str, costo: float) -> tuple[bool, str]:
        if costo < 0 or not nombre.strip():
            return False, "Datos inválidos para la actualización."
        with self.conectar() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """UPDATE destinos 
                   SET nombre = ?, descripcion = ?, actividades = ?, costo = ? 
                   WHERE id = ?""",
                (nombre.strip(), descripcion.strip(), actividades.strip(), costo, id_destino)
            )
            if cursor.rowcount == 0:
                return False, "No se encontró un destino con ese ID."
        return True, "Destino actualizado correctamente."

    def eliminar_destino(self, id_destino: int) -> tuple[bool, str]:
        with self.conectar() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM destinos WHERE id = ?", (id_destino,))
            if cursor.rowcount == 0:
                return False, "No se encontró un destino con ese ID."
        return True, "Destino eliminado correctamente."

    # ==========================================
    # PAQUETES TURÍSTICOS
    # ==========================================
    def crear_paquete(self, nombre: str, fecha_inicio: str, fecha_fin: str, cupos: int, ids_destinos: list[int]) -> tuple[bool, str]:
        if not nombre.strip():
            return False, "El nombre del paquete es obligatorio."
        if not (Seguridad.validar_fecha(fecha_inicio) and Seguridad.validar_fecha(fecha_fin)):
            return False, "Las fechas deben tener formato YYYY-MM-DD."
        if not Seguridad.validar_rango_fechas(fecha_inicio, fecha_fin):
            return False, "La fecha de término no puede ser anterior a la de inicio."
        if cupos <= 0:
            return False, "Los cupos deben ser mayores a 0."
        if not ids_destinos:
            return False, "Debe seleccionar al menos un destino."

        ids_unicos = list(set(ids_destinos))
        with self.conectar() as conn:
            cursor = conn.cursor()
            placeholders = ','.join('?' for _ in ids_unicos)
            cursor.execute(f"SELECT id, costo FROM destinos WHERE id IN ({placeholders})", ids_unicos)
            destinos_encontrados = cursor.fetchall()

            if len(destinos_encontrados) != len(ids_unicos):
                return False, "Uno o más IDs de destino ingresados no existen."

            precio_total = sum(d[1] for d in destinos_encontrados)
            cursor.execute(
                "INSERT INTO paquetes (nombre, fecha_inicio, fecha_fin, cupos, precio_total) VALUES (?, ?, ?, ?, ?)",
                (nombre.strip(), fecha_inicio.strip(), fecha_fin.strip(), cupos, precio_total)
            )
            paquete_id = cursor.lastrowid

            for d_id in ids_unicos:
                cursor.execute("INSERT INTO paquete_destinos (paquete_id, destino_id) VALUES (?, ?)", (paquete_id, d_id))

        return True, f"Paquete '{nombre}' creado. Costo total calculado: ${precio_total:,.0f}"

    def obtener_paquetes_con_destinos(self) -> list[dict]:
        with self.conectar() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id, nombre, fecha_inicio, fecha_fin, cupos, precio_total FROM paquetes")
            paquetes = cursor.fetchall()
            resultado = []
            for p in paquetes:
                cursor.execute('''
                    SELECT d.nombre FROM destinos d
                    JOIN paquete_destinos pd ON d.id = pd.destino_id
                    WHERE pd.paquete_id = ?
                ''', (p[0],))
                nombres_destinos = [row[0] for row in cursor.fetchall()]
                resultado.append({
                    "paquete": PaqueteTuristico(p[0], p[1], p[2], p[3], p[4], p[5]),
                    "destinos": nombres_destinos
                })
        return resultado

    # ==========================================
    # RESERVAS
    # ==========================================
    def crear_reserva(self, usuario_id: int, paquete_id: int) -> tuple[bool, str]:
        with self.conectar() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT cupos, nombre FROM paquetes WHERE id = ?", (paquete_id,))
            paquete = cursor.fetchone()

            if not paquete:
                return False, "El paquete seleccionado no existe."
            if paquete[0] <= 0:
                return False, "No hay cupos disponibles para este paquete."

            fecha_actual = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            cursor.execute(
                "INSERT INTO reservas (usuario_id, paquete_id, fecha_reserva, estado) VALUES (?, ?, ?, ?)",
                (usuario_id, paquete_id, fecha_actual, "CONFIRMADA")
            )
            cursor.execute("UPDATE paquetes SET cupos = cupos - 1 WHERE id = ?", (paquete_id,))

        return True, f"¡Reserva confirmada para '{paquete[1]}'!"

    def obtener_reservas(self, usuario: Usuario) -> list[tuple]:
        with self.conectar() as conn:
            cursor = conn.cursor()
            if usuario.rol == "ADMIN":
                cursor.execute('''
                    SELECT r.id, u.nombre, p.nombre, r.fecha_reserva, r.estado
                    FROM reservas r
                    JOIN usuarios u ON r.usuario_id = u.id
                    JOIN paquetes p ON r.paquete_id = p.id
                ''')
            else:
                cursor.execute('''
                    SELECT r.id, u.nombre, p.nombre, r.fecha_reserva, r.estado
                    FROM reservas r
                    JOIN usuarios u ON r.usuario_id = u.id
                    JOIN paquetes p ON r.paquete_id = p.id
                    WHERE r.usuario_id = ?
                ''', (usuario.id,))
            return cursor.fetchall()