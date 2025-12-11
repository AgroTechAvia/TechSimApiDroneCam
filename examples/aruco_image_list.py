from drone_control_api import Drone
from drone_control_api import PID  
import time
import cv2
import os


ip = "127.0.0.1"
port = "1233"


client = Drone()

# Подключаемся
client.connect(ip, port)

# Сбрасываем скорости
client.setVelXYYaw(0, 0, 0)

# Взлет
client.takeoff()

# устанавливаем целевую высоту
client.setHeight(1.5)

time.sleep(7)

all_id = [] # хранение уникальных ID
start_time = time.time() # сохранение текущего времени
duration = 20  # секунд

while True:
    # Проверка времени
    if time.time() - start_time > duration:
        print("Время вышло!")
        break

    error = client.getArucos()
    # print(error)
    img = client.getArucosImage()
    cv2.imshow('img', img)
    cv2.waitKey(1)
    
    if error:
        print(error)
        for marker in error:
            marker_id = marker['id']
            if marker_id not in all_id:
                    all_id.append(marker_id)

    else:
        continue

    # time.sleep(0.5)

# Создание файлов с новыми данными
def get_next_filename(base_name="Ivanov_Ivan"):
    counter = 1
    while True:
        filename = f"{base_name}_{counter}.txt"
        if not os.path.exists(filename):
            return filename, counter
        counter += 1

filename, file_number = get_next_filename()

# # Перезапись содержимого файла
# filename = "Ivanov_Ivan.txt"

# Создание файла
with open(filename, 'w') as file:
    for i in all_id:
        file.write(f"{i}\n")

print(client.boarding())
time.sleep(3)

client.disconnect()