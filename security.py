import re
from datetime import datetime
import bcrypt


class Seguridad:
    @staticmethod
    def hashear_password(password_plano: str) -> str:
        """Genera un salt aleatorio y encripta la contraseña usando bcrypt."""
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(password_plano.encode('utf-8'), salt)
        return hashed.decode('utf-8')

    @staticmethod
    def verificar_password(password_plano: str, password_hash: str) -> bool:
        """Compara una contraseña en texto plano contra su hash almacenado."""
        return bcrypt.checkpw(password_plano.encode('utf-8'), password_hash.encode('utf-8'))

    @staticmethod
    def validar_email(email: str) -> bool:
        """Valida formato estándar de correo electrónico."""
        patron = r'^[\w\.-]+@[\w\.-]+\.\w+$'
        return re.match(patron, email.strip()) is not None

    @staticmethod
    def validar_fecha(fecha_str: str) -> bool:
        """Valida que la fecha cumpla con el formato YYYY-MM-DD."""
        try:
            datetime.strptime(fecha_str.strip(), "%Y-%m-%d")
            return True
        except ValueError:
            return False

    @staticmethod
    def validar_rango_fechas(fecha_inicio: str, fecha_fin: str) -> bool:
        """Verifica que la fecha de término no sea anterior a la de inicio."""
        try:
            f_ini = datetime.strptime(fecha_inicio.strip(), "%Y-%m-%d")
            f_fin = datetime.strptime(fecha_fin.strip(), "%Y-%m-%d")
            return f_fin >= f_ini
        except ValueError:
            return False