# Nombre del archivo donde se guardará el catálogo
FILENAME = "catalogo.csv"


# -----------------------------
# Funciones de Utilidad y Validación (Sin Excepciones)
# -----------------------------

def normalizar_titulo(titulo):
    """Normaliza el título para comparación: minúsculas y sin espacios redundantes."""
    # Elimina espacios al inicio y final y convierte a minúsculas
    return titulo.lower().strip()


def es_titulo_valido(titulo):
    """Verifica que el título no esté vacío después de eliminar espacios."""
    # Retorna True si el título, después de quitar espacios, no es una cadena vacía
    return bool(titulo.strip())


def obtener_cantidad(prompt):
    """Pide la cantidad al usuario y valida que sea un entero no negativo usando isdigit()."""
    while True:
        cantidad_str = input(prompt).strip()

        # 1. Verificar si la cadena es completamente numérica (positiva) o '0'
        if not cantidad_str.isdigit():
            print("❌ Entrada inválida. Por favor, ingresá un número entero positivo o cero.")
            continue

        # 2. Convertir y verificar que no sea negativa (aunque isdigit() ya lo previene)
        cantidad = int(cantidad_str)
        if cantidad < 0:
            print("❌ La cantidad no puede ser negativa. Debe ser 0 o más.")
            continue

        return cantidad


def buscar_producto_indice(productos, titulo_buscar):
    """Busca un producto por título normalizado y retorna su índice o -1 si no lo encuentra."""
    titulo_normalizado = normalizar_titulo(titulo_buscar)
    for i, p in enumerate(productos):
        if normalizar_titulo(p["TITULO"]) == titulo_normalizado:
            return i
    return -1


# -----------------------------
# 1. Crear archivo inicial (manejo simple de existencia por I/O estándar)
# -----------------------------

def crear_archivo_inicial():
    """Crea el archivo CSV con la cabecera si no existe (usando un chequeo simple)."""

    archivo_existe = False

    # Usaremos el estándar de intentar abrir en 'r'. Si falla, asumimos que no existe.
    try:
        with open(FILENAME, "r", encoding="utf-8") as f:
            f.read(1)  # Intentar leer al menos un byte para confirmar que no está vacío
            archivo_existe = True
        print(f"✅ Archivo '{FILENAME}' ya existe — se cargará el catálogo existente.")
    except FileNotFoundError:
        archivo_existe = False
    except Exception:
        # Si el archivo está vacío o hay otro error, lo tratamos como no existente
        archivo_existe = False

    if not archivo_existe:
        try:
            with open(FILENAME, "w", encoding="utf-8") as f:
                # --- CABECERA REQUERIDA ---
                f.write("TITULO,CANTIDAD\n")
                # ------------------------
                f.write("El Señor de los Anillos,5\n")
                f.write("1984,0\n")
                f.write("Ficciones,3\n")
            print(f"✅ Archivo '{FILENAME}' creado con 3 productos iniciales y cabecera.")
        except Exception as e:
            print(f"❌ Error al crear el archivo inicial: {e}")


# -----------------------------
# 2. Cargar catálogo (Lectura)
# -----------------------------

def leer_productos():
    """Lee el archivo, salta la cabecera y carga los datos en la lista de diccionarios."""
    productos = []

    # NOTA: Mantenemos el try/except para el manejo de archivos
    try:
        with open(FILENAME, "r", encoding="utf-8") as f:

            # Saltar la línea de cabecera
            try:
                next(f)  # consume la primera línea (TITULO,CANTIDAD)
            except StopIteration:
                return productos

            for linea in f:
                linea = linea.strip()
                if not linea:
                    continue

                partes = linea.split(",")

                if len(partes) == 2:
                    titulo = partes[0].strip()
                    cantidad_str = partes[1].strip()

                    # Validación manual sin try/except
                    if not cantidad_str.isdigit():
                        print(f"⚠️  Advertencia: Cantidad inválida '{cantidad_str}' para {titulo}. Usando 0.")
                        cantidad = 0
                    else:
                        cantidad = int(cantidad_str)
                        if cantidad < 0:
                            cantidad = 0  # Asegurar no negativos incluso si el archivo estuviera mal

                    productos.append({
                        "TITULO": titulo,
                        "CANTIDAD": cantidad
                    })

    except FileNotFoundError:
        print("El archivo no existe. Iniciando con catálogo vacío.")

    return productos


# -----------------------------
# Persistencia (Guardado)
# -----------------------------

def guardar_productos_actualizados(productos):
    """Sobrescribe el archivo completo con el contenido actual de la lista."""
    try:
        with open(FILENAME, "w", encoding="utf-8") as f:
            # Escribir la cabecera primero
            f.write("TITULO,CANTIDAD\n")

            for p in productos:
                # Escribimos los productos en formato CSV
                f.write(f"{p['TITULO']},{p['CANTIDAD']}\n")

        # Ocultamos el mensaje de guardado para no saturar el menú
        # print(f"💾 Catálogo guardado con {len(productos)} ítems.")
        pass
    except Exception as e:
        print(f"❌ Error al guardar los productos: {e}")


# -----------------------------
# Funcionalidades del Menú
# -----------------------------

# Opción 1: Ingresar títulos (múltiples)
def ingresar_titulos_multiples(productos):
    """Permite al usuario ingresar una cantidad definida de nuevos títulos."""
    print("\n--- 1. Ingresar Títulos Múltiples ---")

    num_libros_str = input("¿Cuántos libros deseas cargar?: ").strip()

    if not num_libros_str.isdigit():
        print("❌ Entrada inválida. Debes ingresar un número entero.")
        return

    num_libros = int(num_libros_str)

    for i in range(num_libros):
        print(f"\n--- Libro {i + 1} de {num_libros} ---")

        while True:
            titulo = input("Ingresá el TITULO: ").strip()

            if not es_titulo_valido(titulo):
                print("❌ El título no puede estar vacío.")
                continue

            if buscar_producto_indice(productos, titulo) != -1:
                print(f"❌ El título '{titulo}' ya existe. Ingresá uno nuevo o usa la Opción 2 para actualizar.")
                continue

            break  # Título válido y no duplicado

        cantidad = obtener_cantidad("Ingresá la CANTIDAD inicial (>= 0): ")

        productos.append({"TITULO": titulo, "CANTIDAD": cantidad})
        print(f"✅ Título '{titulo}' agregado.")

    guardar_productos_actualizados(productos)


# Opción 2: Ingresar ejemplares (sumar stock a existente)
def ingresar_ejemplares(productos):
    """Suma una cantidad a un título existente."""
    print("\n--- 2. Ingresar Ejemplares (Sumar Stock) ---")
    titulo_buscar = input("Ingresá el TITULO para sumar ejemplares: ").strip()

    if not es_titulo_valido(titulo_buscar):
        print("❌ El título no puede estar vacío.")
        return

    indice = buscar_producto_indice(productos, titulo_buscar)

    if indice != -1:
        producto = productos[indice]
        print(f"Libro encontrado: {producto['TITULO']}. Stock actual: {producto['CANTIDAD']}")

        cantidad_a_sumar = obtener_cantidad("Ingresá la CANTIDAD a sumar: ")

        producto['CANTIDAD'] += cantidad_a_sumar
        print(f"✅ Stock de '{producto['TITULO']}' actualizado a {producto['CANTIDAD']}.")

        guardar_productos_actualizados(productos)
    else:
        print(f"❌ El título '{titulo_buscar}' no se encontró en el catálogo.")


# Opción 3: Mostrar catálogo
def mostrar_catalogo(productos):
    """Lista todos los libros con su stock actual."""
    print("\n--- 3. Catálogo Completo ---")
    if not productos:
        print("El catálogo está vacío.")
        return

    print("---------------------------------")
    print(f"| {'TITULO':<20} | {'CANTIDAD':>8} |")
    print("---------------------------------")
    for p in productos:
        print(f"| {p['TITULO']:<20} | {p['CANTIDAD']:>8} |")
    print("---------------------------------\n")


# Opción 4: Consultar disponibilidad
def consultar_disponibilidad(productos):
    """Busca un título y muestra cuántos ejemplares hay disponibles."""
    print("\n--- 4. Consultar Disponibilidad ---")
    titulo_buscar = input("Ingresá el TITULO a consultar: ").strip()

    if not es_titulo_valido(titulo_buscar):
        print("❌ El título no puede estar vacío.")
        return

    indice = buscar_producto_indice(productos, titulo_buscar)

    if indice != -1:
        producto = productos[indice]
        print(f"✅ Título: {producto['TITULO']} | Ejemplares disponibles: {producto['CANTIDAD']}.")
    else:
        print(f"❌ El título '{titulo_buscar}' no se encontró en el catálogo.")


# Opción 5: Listar agotados
def listar_agotados(productos):
    """Muestra solo los títulos con CANTIDAD == 0."""
    print("\n--- 5. Títulos Agotados ---")
    agotados = [p for p in productos if p['CANTIDAD'] == 0]

    if not agotados:
        print("No hay títulos agotados en el inventario. ¡Excelente!")
        return

    print("---------------------------------")
    print(f"| {'TITULO':<20} | {'CANTIDAD':>8} |")
    print("---------------------------------")
    for p in agotados:
        print(f"| {p['TITULO']:<20} | {p['CANTIDAD']:>8} |")
    print("---------------------------------\n")


# Opción 6: Agregar título (individual)
def agregar_titulo_individual(productos):
    """Alta de un libro individual (validar duplicados) con su cantidad inicial."""
    print("\n--- 6. Agregar Título Individual ---")

    while True:
        titulo = input("Ingresá el TITULO del nuevo libro: ").strip()

        if not es_titulo_valido(titulo):
            print("❌ El título no puede estar vacío.")
            continue

        if buscar_producto_indice(productos, titulo) != -1:
            print(f"❌ El título '{titulo}' ya existe. Usa la Opción 2 o 7 para actualizar.")
            return  # Terminar si es duplicado

        break

    cantidad = obtener_cantidad("Ingresá la CANTIDAD inicial (>= 0): ")

    productos.append({"TITULO": titulo, "CANTIDAD": cantidad})
    print(f"✅ Título '{titulo}' agregado con stock {cantidad}.")

    guardar_productos_actualizados(productos)


# Opción 7: Actualizar ejemplares (préstamo/devolución)
def actualizar_ejemplares(productos):
    """Préstamo (restar 1) o Devolución (sumar 1) a un título existente."""
    print("\n--- 7. Actualizar Ejemplares (Préstamo/Devolución) ---")
    titulo_buscar = input("Ingresá el TITULO: ").strip()

    if not es_titulo_valido(titulo_buscar):
        print("❌ El título no puede estar vacío.")
        return

    indice = buscar_producto_indice(productos, titulo_buscar)

    if indice == -1:
        print(f"❌ El título '{titulo_buscar}' no se encontró en el catálogo.")
        return

    producto = productos[indice]
    print(f"Libro: {producto['TITULO']} | Stock actual: {producto['CANTIDAD']}")

    while True:
        accion = input("¿Qué acción deseas realizar? (P: Préstamo | D: Devolución | C: Cancelar): ").strip().upper()

        if accion == 'P':
            # Préstamo: restar 1 solo si CANTIDAD > 0
            if producto['CANTIDAD'] > 0:
                producto['CANTIDAD'] -= 1
                print(f"✅ Préstamo realizado. Stock restante: {producto['CANTIDAD']}")
                guardar_productos_actualizados(productos)
            else:
                print("❌ Préstamo rechazado. No hay ejemplares disponibles (Stock: 0).")
            break

        elif accion == 'D':
            # Devolución: sumar 1
            producto['CANTIDAD'] += 1
            print(f"✅ Devolución registrada. Stock actual: {producto['CANTIDAD']}")
            guardar_productos_actualizados(productos)
            break

        elif accion == 'C':
            print("Operación cancelada.")
            break

        else:
            print("❌ Opción no válida. Ingresá P, D o C.")


# -----------------------------
# Programa principal con Menú (match/case)
# -----------------------------

def main():
    crear_archivo_inicial()
    productos = leer_productos()

    print("\n=== Gestor de Catálogo de Biblioteca (CSV) ===\n")

    while True:
        print("\n--- MENÚ PRINCIPAL ---")
        print(f"Catálogo cargado: {len(productos)} títulos.")
        print("1. Ingresar Títulos (múltiples) | 2. Ingresar Ejemplares (sumar stock)")
        print("3. Mostrar Catálogo Completo    | 4. Consultar Disponibilidad")
        print("5. Listar Títulos Agotados      | 6. Agregar Título Individual")
        print("7. Actualizar Ejemplares (P/D)  | 8. Salir")
        print("------------------------------------------------------------------")

        opcion = input("Selecciona una opción (1-8): ").strip()

        # Usamos match/case para direccionar las opciones (Python 3.10+)
        match opcion:
            case '1':
                ingresar_titulos_multiples(productos)
            case '2':
                ingresar_ejemplares(productos)
            case '3':
                mostrar_catalogo(productos)
            case '4':
                consultar_disponibilidad(productos)
            case '5':
                listar_agotados(productos)
            case '6':
                agregar_titulo_individual(productos)
            case '7':
                actualizar_ejemplares(productos)
            case '8':
                print("👋 Guardando cambios finales y cerrando la aplicación.")
                # Aseguramos el guardado final (aunque ya se guarda tras cada operación)
                guardar_productos_actualizados(productos)
                break
            case _:
                print("❌ Opción no válida. Por favor, elegí un número del 1 al 8.")


if __name__ == "__main__":
    main()