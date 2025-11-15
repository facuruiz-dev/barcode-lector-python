
import cv2
import winsound
from datetime import datetime, timedelta
from pyzbar.pyzbar import decode
from db.connection import get_db_connection

# Conexión a la DB
connection = get_db_connection()
if connection is None:
    exit("No se pudo conectar a la base de datos")
cursor = connection.cursor(dictionary=True)

# Funcion de registro de ingresos
def registrar_ingreso(barcode):
    # 1. buscar alumno
    cursor.execute("SELECT * FROM alumnos WHERE barcode = %s", (barcode,))
    alumno = cursor.fetchone()

    if not alumno:
        print("❌ Código no registrado:", barcode)
        return
    
    alumno_id = alumno["id"]
    
    # 2. Buscar el último ingreso de ese alumno
    cursor.execute("""
        SELECT fecha, hora
        FROM ingresos
        WHERE id_alumno = %s
        ORDER BY id DESC
        LIMIT 1
    """, (alumno_id,))
    ultimo = cursor.fetchone()

    if ultimo and ultimo['fecha'] and ultimo['hora']:
        # Combinar fecha y hora en un string compatible
        ultima_str = f"{ultimo['fecha']} {ultimo['hora']}"

        # Parsear a datetime (formato año-mes-día hora:minuto:segundo)
        ultima_fecha_hora = datetime.strptime(ultima_str, "%Y-%m-%d %H:%M:%S")

        # Sacar diferencia entre tiempos
        ahora = datetime.now()
        diferencia = ahora - ultima_fecha_hora

        if diferencia < timedelta(minutes=5):
            print("🔴 ALERTA: intento de ingreso repetido.")
            print(f"   - Alumno: {alumno['nombres']} {alumno['apellido']}")
            print(f"   - Último ingreso: {ultima_fecha_hora.strftime("%d-%m-%Y %H:%M:%S")}")
            print(f"   - Intento actual: {ahora.strftime('%d-%m-%Y %H:%M:%S')}")
            print(f"   ==================================================")

            return  # NO registramos el ingreso
        
    # No hay ingreso previo, registrar normalmente
    else: pass

    # 2. registrar ingreso
    fecha = datetime.now().strftime("%Y-%m-%d")
    hora = datetime.now().strftime("%H:%M:%S")

    cursor.execute("""
        INSERT INTO ingresos (id_alumno, fecha, hora)
        VALUES (%s, %s, %s)
    """, (alumno["id"], fecha, hora))

    connection.commit()

    # 3. feedback
    print("✔ Ingreso registrado:")
    print(f"   - Alumno: {alumno['nombres']} {alumno['apellido']}")
    print(f"   - Curso: {alumno['curso']}  | Turno: {alumno['turno']}")
    # print(f"   - Día: {fecha.strftime('%d-%m-%Y')}")
    print(f"   - Hora de Ingreso: {hora}")
    print(f"   ==================================================")


# Iniciar la cámara
cap = cv2.VideoCapture(0)

# Cooldown en segundos
COOLDOWN = 2
last_read_time = datetime.min
last_code = None

print("📷 Lector iniciado. Mostrá un código de barras frente a la cámara.")
print("Presioná 'q' para salir.\n")

while True:
    # Desempaquetado de Tupla
    # "ret" es la lectura exitosa del frame (true / false)
    # "frame" es la imagen analizada (mapa de pixeles)
    ret, frame = cap.read()
    
    # Si falla la lectura (desconexión de la cámara por ej.), termina el ciclo
    if not ret:
        print("⚠️ No se pudo leer la cámara. Deteniendo programa.")
        break

    # Analiza el frame y devuelve una lista de objetos "barcode" por cada código detectado.
    barcodes = decode(frame)
    for barcode in barcodes:
        # Extraer datos del código
        data = barcode.data.decode('utf-8')     # Convierte bytes a string
        tipo = barcode.type                     # Extrae el tipo de código leído (EAN13, CODE128, QR, etc...)

        # Dibujar un rectángulo alrededor del código detectado
        (x, y, w, h) = barcode.rect
        cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)

        # Mostrar la información encima del rectángulo
        text = f"{tipo}: {data}"
        cv2.putText(frame, text, (x, y - 10),
        cv2.FONT_HERSHEY_DUPLEX, 0.6, (0, 0, 255), 2)
        
        # Verificar cooldown: detecta si es un código diferente o si el cooldown ya pasó
        current_time = datetime.now()
        if data != last_code or (current_time - last_read_time).total_seconds() > COOLDOWN:
            
            # Imprimir en consola
            print(f"✅ Código detectado -> Tipo: {tipo}, Datos: {data} \n")

            # Registrar ingreso en la DB
            registrar_ingreso(data)

            # Sonido al finalizar registro del código
            winsound.Beep(1000, 150)  # frecuencia 1000Hz, duración 150ms
            
            # Setea las variables para la próxima lectura
            last_read_time = current_time
            last_code = data

    # Mostrar la imagen con los rectángulos
    cv2.imshow("Lector de código de barras", frame)

    # Salir con la tecla 'q'
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()