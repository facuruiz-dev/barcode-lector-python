
import cv2
import time
import winsound
from pyzbar.pyzbar import decode

# Iniciar la cámara
cap = cv2.VideoCapture(0)

# Cooldown en segundos
COOLDOWN = 2
last_read_time = 0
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
        current_time = time.time()
        if data != last_code or (current_time - last_read_time) > COOLDOWN:
            
            # Imprimir en consola
            print(f"✅ Código detectado -> Tipo: {tipo}, Datos: {data}")

            # Sonido al leer código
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