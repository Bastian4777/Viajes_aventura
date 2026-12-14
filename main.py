import getpass
from database import GestorBaseDatos
from models import Usuario


def mostrar_destinos(db: GestorBaseDatos) -> list:
    destinos = db.obtener_destinos()
    print("\n--- CATÁLOGO DE DESTINOS ---")
    if not destinos:
        print("No hay destinos registrados.")
    else:
        for d in destinos:
            print(f"{d} | Desc: {d.descripcion}")
    return destinos


def mostrar_paquetes(db: GestorBaseDatos) -> list:
    paquetes = db.obtener_paquetes_con_destinos()
    print("\n--- PAQUETES TURÍSTICOS DISPONIBLES ---")
    if not paquetes:
        print("No hay paquetes registrados.")
    else:
        for item in paquetes:
            p = item["paquete"]
            dests = ", ".join(item["destinos"])
            print(f"[{p.id}] {p.nombre} | {p.fecha_inicio} al {p.fecha_fin} | Cupos: {p.cupos} | Precio: ${p.precio_total:,.0f}")
            print(f"    Destinos incluidos: {dests}")
    return paquetes


def menu_administrador(db: GestorBaseDatos, admin: Usuario):
    while True:
        print(f"\n=== PANEL ADMINISTRADOR ({admin.nombre}) ===")
        print("1. Registrar nuevo destino")
        print("2. Listar destinos")
        print("3. Modificar destino")
        print("4. Eliminar destino")
        print("5. Crear paquete turístico")
        print("6. Listar paquetes turísticos")
        print("7. Ver historial global de reservas")
        print("8. Cerrar sesión")
        opcion = input("Seleccione una opción: ").strip()

        if opcion == "1":
            nombre = input("Nombre del destino: ")
            desc = input("Descripción: ")
            act = input("Actividades incluidas: ")
            try:
                costo = float(input("Costo base ($): "))
                exito, msg = db.crear_destino(nombre, desc, act, costo)
                print(f"{'✅' if exito else '❌'} {msg}")
            except ValueError:
                print("❌ Error: El costo debe ser un valor numérico.")

        elif opcion == "2":
            mostrar_destinos(db)

        elif opcion == "3":
            destinos = mostrar_destinos(db)
            if destinos:
                try:
                    id_dest = int(input("Ingrese el ID del destino a modificar: "))
                    nombre = input("Nuevo nombre: ")
                    desc = input("Nueva descripción: ")
                    act = input("Nuevas actividades: ")
                    costo = float(input("Nuevo costo ($): "))
                    exito, msg = db.modificar_destino(id_dest, nombre, desc, act, costo)
                    print(f"{'✅' if exito else '❌'} {msg}")
                except ValueError:
                    print("❌ Error: ID y costo deben ser numéricos.")

        elif opcion == "4":
            destinos = mostrar_destinos(db)
            if destinos:
                try:
                    id_dest = int(input("Ingrese el ID del destino a eliminar: "))
                    exito, msg = db.eliminar_destino(id_dest)
                    print(f"{'✅' if exito else '❌'} {msg}")
                except ValueError:
                    print("❌ Error: El ID debe ser un número entero.")

        elif opcion == "5":
            destinos = mostrar_destinos(db)
            if not destinos:
                print("❌ Debe registrar destinos antes de crear un paquete.")
                continue
            nombre = input("Nombre del paquete: ")
            f_ini = input("Fecha de inicio (YYYY-MM-DD): ")
            f_fin = input("Fecha de término (YYYY-MM-DD): ")
            try:
                cupos = int(input("Cupos disponibles: "))
                ids_raw = input("IDs de destinos separados por coma (ej: 1,2): ")
                ids_lista = [int(x.strip()) for x in ids_raw.split(",") if x.strip()]
                exito, msg = db.crear_paquete(nombre, f_ini, f_fin, cupos, ids_lista)
                print(f"{'✅' if exito else '❌'} {msg}")
            except ValueError:
                print("❌ Error: Verifique que cupos e IDs sean números enteros.")

        elif opcion == "6":
            mostrar_paquetes(db)

        elif opcion == "7":
            reservas = db.obtener_reservas(admin)
            print("\n--- HISTORIAL GLOBAL DE RESERVAS ---")
            if not reservas:
                print("No existen reservas registradas.")
            for r in reservas:
                print(f"Reserva #{r[0]} | Cliente: {r[1]} | Paquete: {r[2]} | Fecha: {r[3]} | Estado: {r[4]}")

        elif opcion == "8":
            print("Cerrando sesión de administrador...")
            break
        else:
            print("❌ Opción no válida.")


def menu_cliente(db: GestorBaseDatos, cliente: Usuario):
    while True:
        print(f"\n=== PANEL CLIENTE ({cliente.nombre}) ===")
        print("1. Ver paquetes turísticos disponibles")
        print("2. Reservar un paquete")
        print("3. Ver mi historial de reservas")
        print("4. Cerrar sesión")
        opcion = input("Seleccione una opción: ").strip()

        if opcion == "1":
            mostrar_paquetes(db)

        elif opcion == "2":
            paquetes = mostrar_paquetes(db)
            if paquetes:
                try:
                    id_paq = int(input("Ingrese el ID del paquete que desea reservar: "))
                    exito, msg = db.crear_reserva(cliente.id, id_paq)
                    print(f"{'✅' if exito else '❌'} {msg}")
                except ValueError:
                    print("❌ Error: El ID debe ser un número entero.")

        elif opcion == "3":
            reservas = db.obtener_reservas(cliente)
            print("\n--- MIS RESERVAS ---")
            if not reservas:
                print("Aún no has realizado reservas.")
            for r in reservas:
                print(f"Reserva #{r[0]} | Paquete: {r[2]} | Fecha: {r[3]} | Estado: {r[4]}")

        elif opcion == "4":
            print("Cerrando sesión...")
            break
        else:
            print("❌ Opción no válida.")


def main():
    db = GestorBaseDatos()
    while True:
        print("\n========================================")
        print("   SISTEMA DE GESTIÓN - VIAJES AVENTURA ")
        print("========================================")
        print("1. Iniciar Sesión")
        print("2. Registrarse como Cliente")
        print("3. Salir")
        opcion = input("Seleccione una opción: ").strip()

        if opcion == "1":
            email = input("Correo electrónico: ")
            password = getpass.getpass("Contraseña (oculta al escribir): ")
            usuario = db.autenticar_usuario(email, password)
            if usuario:
                print(f"\n👋 ¡Bienvenido/a, {usuario.nombre}!")
                if usuario.rol == "ADMIN":
                    menu_administrador(db, usuario)
                else:
                    menu_cliente(db, usuario)
            else:
                print("❌ Credenciales incorrectas.")

        elif opcion == "2":
            nombre = input("Nombre completo: ")
            email = input("Correo electrónico: ")
            password = getpass.getpass("Cree una contraseña (mín. 6 caracteres): ")
            exito, msg = db.registrar_usuario(nombre, email, password)
            print(f"{'✅' if exito else '❌'} {msg}")

        elif opcion == "3":
            print("¡Gracias por usar Viajes Aventura!")
            break
        else:
            print("❌ Opción no válida.")


if __name__ == "__main__":
    main()