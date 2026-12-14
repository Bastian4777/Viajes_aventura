class Usuario:
    def __init__(self, id_usuario: int, nombre: str, email: str, rol: str):
        self.id = id_usuario
        self.nombre = nombre
        self.email = email
        self.rol = rol

    def __str__(self):
        return f"{self.nombre} ({self.email}) - Rol: {self.rol}"


class Destino:
    def __init__(self, id_destino: int, nombre: str, descripcion: str, actividades: str, costo: float):
        self.id = id_destino
        self.nombre = nombre
        self.descripcion = descripcion
        self.actividades = actividades
        self.costo = costo

    def __str__(self):
        return f"[{self.id}] {self.nombre} - ${self.costo:,.0f} | {self.actividades}"


class PaqueteTuristico:
    def __init__(self, id_paquete: int, nombre: str, fecha_inicio: str, fecha_fin: str, cupos: int, precio_total: float):
        self.id = id_paquete
        self.nombre = nombre
        self.fecha_inicio = fecha_inicio
        self.fecha_fin = fecha_fin
        self.cupos = cupos
        self.precio_total = precio_total


class Reserva:
    def __init__(self, id_reserva: int, usuario_id: int, paquete_id: int, fecha_reserva: str, estado: str):
        self.id = id_reserva
        self.usuario_id = usuario_id
        self.paquete_id = paquete_id
        self.fecha_reserva = fecha_reserva
        self.estado = estado