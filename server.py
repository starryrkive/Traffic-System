import socket
import json
import time
import threading
from congestion import analyze_traffic
from crypto_utils import load_private_key, sign_data

UDP_PORT = 5005
SERVER_ID = "TRAFFIC-SERVER-1"

private_key = load_private_key()

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind(("0.0.0.0", UDP_PORT))

print(f"[BOOT] {SERVER_ID} running on port {UDP_PORT}")

# 🔴 Track clients
clients_last_seen = {}     # addr -> last timestamp
clients_active = {}        # addr -> True/False

DISCONNECT_TIMEOUT = 5     # seconds


# 🔁 Background thread to detect disconnects
def monitor_clients():
    while True:
        current_time = time.time()

        for addr in list(clients_last_seen.keys()):
            last_seen = clients_last_seen[addr]

            # If timeout exceeded
            if current_time - last_seen > DISCONNECT_TIMEOUT:
                if clients_active.get(addr, True):
                    print(f"""
[CLIENT DISCONNECTED]
 Client : {addr[0]}:{addr[1]}
 Reason : No data received for {DISCONNECT_TIMEOUT} sec
""")
                    clients_active[addr] = False

        time.sleep(1)


# Start monitoring thread
threading.Thread(target=monitor_clients, daemon=True).start()


while True:
    data, addr = sock.recvfrom(4096)
    client_ip, client_port = addr

    try:
        message = json.loads(data.decode())

        # 🔹 Update heartbeat
        clients_last_seen[addr] = time.time()

        # 🔹 If client was previously disconnected → mark reconnected
        if not clients_active.get(addr, True):
            print(f"""
[CLIENT RECONNECTED]
 Client : {client_ip}:{client_port}
""")
            clients_active[addr] = True

        # ---------------- HANDSHAKE ----------------
        if message.get("type") == "HELLO":
            print(f"[HANDSHAKE] Client connected → {client_ip}:{client_port}")

            clients_active[addr] = True

            ack = json.dumps({
                "type": "ACK",
                "server_id": SERVER_ID
            })

            sock.sendto(ack.encode(), addr)
            continue

        # ---------------- TRAFFIC DATA ----------------
        intersection_id = message["intersection_id"]
        vehicle_count = message["vehicle_count"]

        print(f"""
[REQUEST RECEIVED]
 From        : {client_ip}:{client_port}
 Intersection: {intersection_id}
 Vehicles    : {vehicle_count}
""")

        decision = analyze_traffic(vehicle_count)

        decision_full = {
            "server_id": SERVER_ID,
            "intersection_id": intersection_id,
            "signal": decision["signal"],
            "duration": decision["duration"],
            "reason": decision["reason"]
        }

        decision_bytes = json.dumps(
            decision_full,
            sort_keys=True,
            separators=(',', ':')
        ).encode('utf-8')

        signature = sign_data(private_key, decision_bytes)

        packet = json.dumps({
            "data": decision_full,
            "signature": signature.hex()
        })

        print(f"""
[RESPONSE SENT]
 To          : {client_ip}:{client_port}
 Signal      : {decision_full['signal']}
 Duration    : {decision_full['duration']}
 Reason      : {decision_full['reason']}
""")

        sock.sendto(packet.encode(), addr)

    except Exception as e:
        print("[SERVER ERROR]", e)
