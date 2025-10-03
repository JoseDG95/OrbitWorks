import socket
import struct
import tkinter as tk
from tkinter import messagebox
import time

def send_telecommand(state, raw_tc=None):
    client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client_socket.connect(('localhost', 12345))

    if raw_tc:
        # Send raw telecommand
        tc = bytes.fromhex(raw_tc)
    else:
        # Example Telecommand (TC) to send
        appID = 0x10
        commandID = 0x01
        loadID = 0x02
        reserved = 0
        tc = struct.pack('>BBBB', appID, commandID, loadID, (state << 7) | reserved)

    # Send the telecommand to the server
    client_socket.sendall(tc)

    # Receive the response from the server
    response = client_socket.recv(1024)
    if response:
        try:
            # Try to unpack the response as telemetry
            appID, tmID, loadID, byte3, current, voltage = struct.unpack('>BBBBHH', response)
            state = (byte3 >> 7) & 0x01
            ocp_flag = (byte3 >> 6) & 0x01
            reserved = byte3 & 0x3F

            # Convert current and voltage to engineering values
            current_a = current / 1000.0
            voltage_v = voltage / 1000.0

            # Make a decision based on the telemetry values
            decision = "KEEP_ON"
            reason = "all nominal"
            if voltage_v < 26.5 or current_a < 1.8 or current_a > 2.2 or ocp_flag == 1:
                decision = "SHUTDOWN"
                reason = "limit violated"

            # Log the decoded values and decision
            log_line = f"{time.strftime('%Y-%m-%dT%H:%M:%S')},{voltage_v},{current_a},{ocp_flag},{decision},{reason}"
            print(log_line)

            # Optionally, write the log line to a file
            with open("telemetry_log.txt", "a") as log_file:
                log_file.write(log_line + "\n")

        except struct.error:
            # If unpacking fails, it means the response is an error message
            error_message = response.decode('utf-8')
            messagebox.showerror("Error", error_message)

    client_socket.close()

def on_send_button_click():
    state = state_var.get()
    raw_tc = raw_tc_entry.get().strip()
    if raw_tc:
        send_telecommand(state, raw_tc)
    else:
        send_telecommand(state)

def on_exit_button_click():
    root.quit()

# Create the main window
root = tk.Tk()
root.title("Telecommand Client")

# Create and place widgets
state_var = tk.IntVar(value=1)  # Default state is ON
tk.Label(root, text="State (ON/OFF):").grid(row=0, column=0, padx=10, pady=10)
tk.Radiobutton(root, text="ON", variable=state_var, value=1).grid(row=0, column=1, padx=10, pady=10)
tk.Radiobutton(root, text="OFF", variable=state_var, value=0).grid(row=0, column=2, padx=10, pady=10)

tk.Label(root, text="Raw Telecommand (hex):").grid(row=1, column=0, padx=10, pady=10)
raw_tc_entry = tk.Entry(root, width=50)
raw_tc_entry.grid(row=1, column=1, columnspan=2, padx=10, pady=10)

send_button = tk.Button(root, text="Send Telecommand", command=on_send_button_click)
send_button.grid(row=2, column=0, columnspan=3, pady=10)

exit_button = tk.Button(root, text="Exit", command=on_exit_button_click)
exit_button.grid(row=3, column=0, columnspan=3, pady=10)

# Run the application
root.mainloop()