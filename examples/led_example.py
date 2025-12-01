from drone_control_api import Drone
import time

ip = '127.0.0.1'
port = "1233"

color_red = [255, 0, 0]
color_green = [0, 255, 0]
color_blue = [0, 0, 255]

color_black = [0, 0, 0]

def main():
    client = Drone()

    client.connect(ip, port)
    
    time.sleep(5)

    try:

        while True:
            client.setLedColor(color_red)
            time.sleep(1)
            client.setLedColor(color_green)
            time.sleep(1)
            client.setLedColor(color_blue)
            time.sleep(1)
            client.setLedColor(color_black)
            time.sleep(1)
    except Exception as err:
        print(f"[ERROR] {err}")

        client.disconnect()


if __name__ == "__main__":
    main()