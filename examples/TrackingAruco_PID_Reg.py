from drone_control_api import Drone
from drone_control_api.pid import PID
import time
import cv2

ip = "127.0.0.1"
port = "1233"

#  Функция поиска маркера
def search_aruco (yaw_vel):
    client.setVelXYYaw(0, 0, yaw_vel)
    aruco_state = True
    while aruco_state: 
        errors = client.getArucos()
        if errors:
            aruco_state = False
            client.setVelXYYaw(0, 0, 0)

# Функция рассчета ошибок
def tracking_aruco():
    pid_pitch = PID(0.3, 0.0, 0.8)
    pid_roll = PID(0.3, 0.0, 0.8)
    pid_yaw = PID(0.5, 0.0, 0.2)
    distance = 2 # Целевая дистанция
    accuracy_yaw = 0.1 # Допустимая ошибка по yaw
    accuracy = 0.15 # Допустимая ошибка
    while True:
        error = client.getArucos()
        img = client.getArucosImage()
        cv2.imshow('img', img)
        cv2.waitKey(1)

        if error:
            distance_to_marker = error[0]['pose']['position']['z']
            pitch_error = distance_to_marker - distance
            roll_error = error[0]['pose']['position']['x']
            yaw_error = -1 * error[0]['pose']['orientation']['z']
            # height_error = error[0]['pose']['position']['y']

            # если выравнивание произошло, выходим из цикла
            if abs(pitch_error) < accuracy and abs(roll_error) < accuracy and abs(yaw_error) < accuracy_yaw:
                client.setVelXYYaw(0, 0, 0)
                time.sleep(1)
                print("Выравнивание произошло")
                break
            else:
                aruco_regulation (pitch_error, roll_error, yaw_error, pid_pitch, pid_roll, pid_yaw)
                # height_regulation(height_error)

        else:
            aruco_regulation (pitch_error, roll_error, 0, pid_pitch, pid_roll, pid_yaw)
            print (f"Маркер потерян! Поиск:")
            print (f"pitch_error = {pitch_error}, \
                   roll_error = {roll_error}")

# Функция выравнивания по маркеру
def aruco_regulation(pitch_error, roll_error, yaw_error, pid_pitch:PID, pid_roll:PID, pid_yaw:PID):
    pid_pitch.update_control(pitch_error)
    PID_pitch = pid_pitch.get_control()
    PID_pitch = constrain (PID_pitch, 0.3)
    pid_roll.update_control(roll_error)
    PID_roll = pid_roll.get_control()
    PID_roll = constrain (PID_roll, 0.3)
    pid_yaw.update_control(yaw_error)
    PID_yaw = pid_yaw.get_control()
    PID_yaw = constrain (yaw_error, 0.5)

    client.setVelXYYaw(0, 0, PID_yaw)
    client.setVelXYYaw(PID_pitch, PID_roll, PID_yaw)

    print(f'PID_pitch: {PID_pitch}, PID_roll: {PID_roll}, PID_yaw: {PID_yaw}')

def height_regulation(height_error):
    current_height = client.getHeightRange() 
    new_height = current_height - height_error
    print(f"Новая высота {new_height}")
    client.setHeight(new_height)

# Функция ограничения значений
def constrain (value, threshold):
    if value > threshold:
        value = threshold
    if value < -threshold:
        value = -threshold
    return value
            
client = Drone()

# Подключаемся
print("connected?", client.connect(ip, port), "\n")
# Сбрасываем скорости
print("VelCorrect", client.setVelXYYaw(0,0,0),"\n")

# Взлет
client.takeoff()
client.setHeight(1.5)
time.sleep(7)

# Ищем маркер
# search_aruco(-0.5)

client.setYaw(0)

# Выравнивание относительно маркера
tracking_aruco()

print("Посадка")
client.setVelXYYaw(0, 0, 0)
client.boarding()
time.sleep(3)
client.disconnect()