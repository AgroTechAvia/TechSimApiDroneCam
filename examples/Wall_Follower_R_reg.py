
from drone_control_api import Drone
import time

ip = "127.0.0.1"
port = "1233"

def wall_follow():
    accuracy = 0.15
    distance = 1.5
    response_distance = 2
    max_speed_roll = -0.2

    while True:
        distance_to_wall = client.getUltrasonic()[0]['value']
        distance_to_wall /= 100
        pitch_error = distance_to_wall - distance
        print(f'pitch_error: {pitch_error}, distance to wall: {distance_to_wall}') 

        if distance_to_wall == 0.0:
                client.setVelXYYaw(0, 0, 0)
                break
            
        # если целевое расстояние достигнуто, летим вдоль стены
        if abs(pitch_error) <= accuracy: 
            client.setVelXY(0.0, max_speed_roll)
            client.setDiod(0, 255, 0)

        # если целевое расстояние не достигнуто, выравнивание при помощи PID
        elif distance_to_wall < response_distance:   
            r_regulator(pitch_error, 0) 
            client.setDiod(0, 0, 255)

        # если дрон далеко, летим вперед
        else: 
            client.setVelXY(0.25, 0)
            client.setDiod(255, 0, 0)


def r_regulator(pitch_error, max_speed_roll):
    pitch_speed = sign(pitch_error) * 0.75
    min_vel_pitch = 0.16
    if abs(pitch_speed) < min_vel_pitch:
        if pitch_speed < 0:
            pitch_speed = -min_vel_pitch
        elif pitch_speed > 0:
            pitch_speed = min_vel_pitch
    client.setVelXY(pitch_speed, max_speed_roll) 
    print(pitch_speed, max_speed_roll)

def sign(value):
    if value >= 0:
        value = 0.2
    else:
        value = -0.2
    return value 

client = Drone()

print("connected?", client.connect(ip, port), "\n")
print("VelCorrect", client.setVelXYYaw(0,0,0),"\n")
print("takeoff?", client.takeoff(), "\n")
client.setHeight(1)
time.sleep(5)
wall_follow()

