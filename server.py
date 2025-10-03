# -*- coding: utf-8 -*-
"""
Created on Thu Oct  2 09:01:45 2025

@author: Jose J.
"""

import socket
import struct
import time
import random

def process_telecommand(tc):
    # Byte    Bits        Field               Description
    # 0       7..0        APID                Application ID (fixed 0x10)
    # 1       7..0        Command ID          0x01 = SET_LOAD
    # 2       7..0        Load ID             Always 2 in this  challenge
    # 3       7           State               1 = ON, 0 = OFF
    # 3       6..0        Reserved            Always 0

    # Check tc length and complete with 0's
    binTc = str.zfill(bin(tc)[2:], 32)
    # Separate TC in Bytes
    byte0 = int(f"0b{binTc[0:8]}", 2)
    byte1 = int(f"0b{binTc[8:16]}", 2)
    byte2 = int(f"0b{binTc[16:24]}", 2)
    byte3 = int(f"0b{binTc[24:32]}", 2)

    print(f"byte0 -> {hex(byte0)}")
    print(f"byte1 -> {hex(byte1)}")
    print(f"byte2 -> {hex(byte2)}")
    print(f"byte3 -> {hex(byte3)}")

    if byte0 != 0x10:
        return f"Application ID not recognized - {hex(byte0)}"
    if byte1 != 0x01:
        return f"Command ID not recognized - {hex(byte1)}"
    if byte2 != 0x02:
        return f"Load ID not recognized - {hex(byte2)}"

    byte3Bin = binTc[24:32]
    state = byte3Bin[0]
    reservedPart = byte3Bin[1:]

    if reservedPart != '0000000':
        print("TC is incorrect")
        return f"Wrong format in byte 3, reserved part must be 0's not {reservedPart}"

    print(f"TC is correct, return -> {state}")
    return int(state)

def build_telemetry():
    # Byte    Bits        Field               Description
    # 0       7..0        APID                Application ID (fixed 0x20)
    # 1       7..0        TM ID               0x81 = TM_LOAD_STATUS
    # 2       7..0        Load ID             Always 2 in this  challenge
    # 3       7           State               1 = ON, 0 = OFF
    # 3       6           OCP Flag            1 = Overcurrent
    # 3       5..0        Reserved            -
    # 4–5     15..0       Current (mA)        Unsigned int16 (e.g., 2000 = 2.0 A)
    # 6–7     15..0       Bus Volt (mV)       Unsigned int16 (e.g., 28000 = 28.0 V)

    # Simulation of Telemetry Acquisition
    appID = 0x20
    tmID = 0x81
    loadID = 0x02
    status = random.randint(0, 1)
    overcurrent = int(random.randint(1, 10) > 8)
    reserved = 0
    current = random.randint(1750, 2250)
    voltage = random.randint(27000, 29000)

    # Pack the telemetry data into a binary format
    telemetry = struct.pack('>BBBBHH', appID, tmID, loadID, (status << 7) | (overcurrent << 6) | reserved, current, voltage)
    print(f"Telemetry built is -> {telemetry}")
    return telemetry

def start_server(host='localhost', port=12345):
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.bind((host, port))
    server_socket.listen(5)
    print(f"Server listening on {host}:{port}")

    while True:
        client_socket, addr = server_socket.accept()
        print(f"Connection from {addr}")

        try:
            while True:
                data = client_socket.recv(4)
                if not data:
                    break

                tc = struct.unpack('>I', data)[0]
                state = process_telecommand(tc)
                if isinstance(state, str):
                    client_socket.sendall(state.encode())
                else:
                    telemetry = build_telemetry()
                    client_socket.sendall(telemetry)
        except Exception as e:
            print(f"Error: {e}")
        finally:
            client_socket.close()

if __name__ == "__main__":
    start_server()

# def server():
#     with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
#         s.bind(('localhost', 65432))
#         s.listen()
#         print("Server listening on port 65432")
        
#         conn, addr = s.accept()
#         with conn:
#             print(f"Connected by {addr}")
#             while True:
#                 tc = conn.recv(3)
#                 if not tc:
#                     break
#                 tcSent = process_telecommand(tc)
#                 if isinstance(tcSent, str):
#                     print(f"Error in TC sending: {tcSent}")
#                     break
#                 conn.sendall(tm)
#                 log_decision(bus_voltage_v, current_a, ocp_flag)

# def log_decision(bus_voltage_v, current_a, ocp_flag):
#     # Decision logic
#     if bus_voltage_v >= 26.5 and 1.8 <= current_a <= 2.2 and ocp_flag == 0:
#         decision = "Nominal"
#         reason = "All parameters within limits"
#     else:
#         decision = "Shutdown"
#         reason = "Parameter out of limits"

#     # Log the decision
#     with open("log.txt", "a") as log_file:
#         log_file.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')}, {bus_voltage_v:.2f}, {current_a:.2f}, {ocp_flag}, {decision}, {reason}\n")

# if __name__ == "__main__":
#     server()