import socket
import json
import threading
import time
import random
from crypto_utils import load_public_key, verify_signature

SERVER_IP = input("Enter Server IP (default: 127.0.0.1): ") or "127.0.0.1"
PORT = 5005

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
public_key = load_public_key()

print(f"[CLIENT] Connecting to {SERVER_IP}:{PORT}")

# ---------------- HANDSHAKE ----------------
hello_msg = json.dumps({"type": "HELLO"})
sock.sendto(hello_msg.encode(), (SERVER_IP, PORT))

data, _ = sock.recvfrom(4096)
response = json.loads(data.decode())

if response.get("type") == "ACK":
    print(f"[CONNECTED] Server: {response['server_id']}")
else:
    print("[ERROR] Handshake failed")
    exit()


def run_intersection(intersection_id):
    print(f"[INTERSECTION {intersection_id}] ACTIVE")

    failure_count = 0
    DISCONNECT_THRESHOLD = 3
    connected = True

    while True:
        vehicle_count = random.randint(10, 80)

        message = {
            "intersection_id": intersection_id,
            "vehicle_count": vehicle_count
        }

        sock.sendto(json.dumps(message).encode(), (SERVER_IP, PORT))

        try:
            sock.settimeout(2)
            data, _ = sock.recvfrom(4096)

            # ✅ Reset failures on success
            failure_count = 0

            if not connected:
                print(f"[RECONNECTED] {intersection_id} back online")
                connected = True

            response = json.loads(data.decode())
            received_data = response["data"]
            received_signature = bytes.fromhex(response["signature"])

            data_bytes = json.dumps(
                received_data,
                sort_keys=True,
                separators=(',', ':')
            ).encode('utf-8')

            if verify_signature(public_key, data_bytes, received_signature):
                print(f"""
[TRAFFIC UPDATE]
 Intersection : {received_data['intersection_id']}
 Vehicles     : {vehicle_count}
 Signal       : {received_data['signal']}
 Duration     : {received_data['duration']} sec
 Reason       : {received_data['reason']}
 Server       : {received_data['server_id']}
""")
            else:
                print(f"[SECURITY ALERT] Invalid signature!")

        except socket.timeout:
            failure_count += 1

            print(f"[TIMEOUT] {intersection_id} ({failure_count})")

            if failure_count >= DISCONNECT_THRESHOLD and connected:
                print(f"""
[DISCONNECTED]
 Intersection : {intersection_id}
 Reason       : Server not responding
""")
                connected = False

        time.sleep(2)


# ---------------- MULTI-THREAD ----------------
threads = []

for i in ["A1", "B2", "C3"]:
    t = threading.Thread(target=run_intersection, args=(i,))
    t.start()
    threads.append(t)

for t in threads:
    t.join()
