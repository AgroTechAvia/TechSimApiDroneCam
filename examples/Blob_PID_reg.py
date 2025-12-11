import time
from drone_control_api import Drone
from drone_control_api.pid import PID
import datetime
import math
import cv2

ip = "127.0.0.1"
port = "1233"

last_time = None

def traking_blob(target_area):
    # Настройка PID регулятора для компоненты ROLL(в данном случае P-регулятор)
    pid_pitch = PID(0.0015, 0.0, 0.2)
    pid_roll = PID(0.0015, 0.0, 0.2)
    camera_center_x = 320/2
    camera_center_y = 240/2
    blob_area = 0
    accuracy_area = 50
    accuracy = 10
    flag = False

    while True:
        error = client.getBlobs()
        if error:
                flag = True
                image = client.getBlobsImage()
                cv2.imshow("blob", image)
                cv2.waitKey(1)
                blob_area = error[0]["size"]["x"] * error[0]["size"]["y"]
                pitch_error = target_area - blob_area
                roll_error = error[0]["center"]["x"] - camera_center_x
                height_error = error[0]["center"]["y"] - camera_center_y

                if abs(pitch_error)<=accuracy_area and abs(roll_error)<=accuracy and abs(height_error)<=accuracy:
                    client.setVelXYYaw(0.0, 0.0, 0.0)
                    time.sleep(1)
                    break
                else:
                    blob_Regulation(pitch_error, roll_error, pid_pitch, pid_roll)
                    height_regulation(height_error)
            
        else:
            if flag:
                blob_Regulation(pitch_error, roll_error, pid_pitch, pid_roll)
                print("Блоб потерян")
                # client.setVelXYYaw(0.0, 0.0, 0.0)
                time.sleep(1)
            else:
                client.setVelXYYaw(0.3, 0.0, 0.0)
                print('Блоб не найден')
            
def blob_Regulation(pitch_error, roll_error, pid_pitch:PID, pid_roll:PID):
    pid_pitch.update_control(pitch_error)
    PID_PITCH = pid_pitch.get_control()
    PID_PITCH = constrain(PID_PITCH, 0.3)
    pid_roll.update_control(roll_error)
    PID_ROLL = pid_roll.get_control()
    PID_ROLL = constrain(PID_ROLL, 0.3)
    print(f'pitch_error: {pitch_error}, roll_error: {roll_error}')
    print(f"PID: {PID_PITCH, PID_ROLL}")
    client.setVelXYYaw(PID_PITCH, PID_ROLL, 0)

def height_regulation(height_error):
    height = client.getHeightRange()
    height_error *= 0.01
    new_height = height - height_error
    print(f'New_height {new_height}')
    client.setHeight(new_height)

# Функция для ограничения значения переменной
def constrain(value, threshold):
   if value > threshold:
       value = threshold
   if value < -threshold:
       value = -threshold
   return value       

client = Drone()

print("connected?", client.connect(ip, port), "\n")
time.sleep(2)
print("VelCorrect", client.setVelXYYaw(0,0,0),"\n")
client.takeoff()
client.setHeight(1.5)
time.sleep(7)
# client.setYaw(1.57)
traking_blob(900)
print("VelCorrect", client.setVelXYYaw(0.0, 0.0, 0.0),"\n")
time.sleep(1)
print("boarding?", client.boarding(), "\n")
client.disconnect()