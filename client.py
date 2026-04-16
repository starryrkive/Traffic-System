# client.py

# Simulates multiple intersections and connects to server via user-input IP

import socket
import json
import time
import random
import threading
from crypto_utils import load_public_key, verify_signature

PORT = 5005

# Ask for server IP at runtime
user_ip = input("Enter Server IP (default: 127.0.0.1): ").strip()

if user_ip == "":
    SERVER_IP = "127.0.0.1"
else:
    SERVER_IP = user_ip

print(f"[CLIENT] Connecting to server at {SERVER_IP}")
print("[CLIENT] Ready. Sending traffic data...\n")

# Load server public key
server_public = load_public_key()

# Intersections simulated
INTERSECTIONS = ["A1", "B2", "C3"]

packet_counter = 0


def run_intersection(intersection_id):
    global packet_counter

    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

    print(f"[CLIENT-{intersection_id}] Started")

    while True:
        # Generate random traffic
        vehicle_count = random.randint(5, 100)

        message = {
            "intersection_id": intersection_id,
            "vehicle_count": vehicle_count
        }

        # Send to server
        sock.sendto(json.dumps(message).encode(), (SERVER_IP, PORT))

        print(f"[CLIENT-{intersection_id}] Sent: {vehicle_count}")

        # Receive response
        data, _ = sock.recvfrom(4096)

        packet = json.loads(data.decode())

        decision = packet["data"]
        signature = bytes.fromhex(packet["signature"])

        # Deterministic JSON for verification
        decision_bytes = json.dumps(
            decision,
            sort_keys=True,
            separators=(',', ':')
        ).encode()

        # Verify signature
        valid = verify_signature(server_public, decision_bytes, signature)

        if valid:
            packet_counter += 1

            print("\n========== PACKET ==========")
            print(f"Packet Number   : {packet_counter}")
            print(f"Intersection ID : {decision['intersection_id']}")
            print(f"Vehicle Count   : {vehicle_count}")
            print(f"Signal Status   : {decision['signal']}")
            print(f"Duration        : {decision['duration']} sec")
            print(f"Traffic Status  : {decision['reason']}")

            if decision["signal"] == "GREEN":
                print("Suggestion      : Increase GREEN signal duration")
            else:
                print("Suggestion      : Maintain RED / low traffic")

            print("============================\n")

        else:
            print(f"[WARNING-{intersection_id}] Invalid signature!")

        time.sleep(random.randint(2, 4))


# Start threads
if __name__ == "__main__":
    threads = []

    for intersection in INTERSECTIONS:
        t = threading.Thread(target=run_intersection, args=(intersection,))
        t.start()
        threads.append(t)

    for t in threads:
        t.join()