import time 
from drone_control_api import Drone 
from drone_control_api.pid import PID
import datetime 

ip = "127.0.0.1" 
port = "1233" 

def WallFollow():
    pid_pitch= PID(0.5, 0.0, 0.5)
    accuracy = 0.15
    distance = 1.5
    response_distance = 2
    max_speed_roll = 0.2

    while True: 
        try: 
            distance_to_wall = client.getUltrasonic()[0]['value']
            distance_to_wall /= 100 # переводим сантиметры в метры
            pitch_error = distance_to_wall - distance
            print(f'pitch_error: {pitch_error}, distance to wall: {distance_to_wall}') 

            # если расстояние до стены больше 4 м, дальномер вернет 0. Выходим из цикла
            if distance_to_wall == 0.0:
                client.setVelXYYaw(0, 0, 0)
                break
            
            # если целевое расстояние достигнуто, летим вдоль стены
            if abs(pitch_error) <= accuracy: 
                client.setVelXY(0.0, max_speed_roll)
                client.setDiod(0, 255, 0)

            # если целевое расстояние не достигнуто, выравнивание при помощи PID
            elif distance_to_wall < response_distance:   
                DefaultRegulation(pitch_error, pid_pitch, 0) 
                client.setDiod(0, 0, 255)

            # если дрон далеко, летим вперед
            else: 
                client.setVelXY(0.25, 0)
                client.setDiod(255, 0, 0)

        except KeyboardInterrupt: 
            print("KeyboardInterrupt detected, landing the drone...") 
            break 

def DefaultRegulation(pitch_error, pid_pitch: PID, max_speed_roll): 
    max_pid = 0.2
    pid_pitch.update_control(pitch_error) 
    PID_PITCH = pid_pitch.get_control() 
    PID_PITCH = constrain(PID_PITCH, max_pid)
    client.setVelXY(PID_PITCH, max_speed_roll)
    print(f"PID Control: PITCH={PID_PITCH}, ROLL={max_speed_roll}") 

def constrain(value, threshold): 
    if value > threshold: 
        value = threshold 
    if value < -threshold: 
        value = -threshold 
    return value 

client = Drone() 

print("connected?", client.connect(ip, port), "\n") 
print("VelCorrect", client.setVelXYYaw(0,0,0),"\n") 
print("takeoff?", client.takeoff(), "\n") 
client.setHeight(1) 
time.sleep(5) 

print("Wall Follow: ", WallFollow(), "\n") 
print("VelCorrect", client.setVelXYYaw(0, 0, 0),"\n")
print("boarding?", client.boarding(), "\n")
print("disconnected?", client.disconnect(), "\n")