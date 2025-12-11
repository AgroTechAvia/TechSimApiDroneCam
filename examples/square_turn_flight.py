from drone_control_api import Drone
from drone_control_api import PID

import time
import math

ip = '127.0.0.1'
port = "1233"


def main():

    client = Drone()

     # подключение
    client.connect(ip, port)
    
    # взлет
    client.takeoff()
   
    time.sleep(8)

    # полет вперед на 2 метра вперед
    client.gotoXYdrone(2, 0)

    # поворот на 90 градусов влево
    client.setYaw(-1.57) # еденица измерения в радианах

    client.gotoXYdrone(2, 0)

    client.setYaw(3.14)
    
    client.gotoXYdrone(2, 0)

    client.setYaw(1.57)
    
    client.gotoXYdrone(2, 0)

    client.setYaw(0)

    client.boarding()

    time.sleep(1)

    client.disconnect()



if __name__ == "__main__":
    main()

