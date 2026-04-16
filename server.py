# server.py

# This server:
# 1. Receives traffic data from multiple clients via UDP
# 2. Analyzes congestion
# 3. Sends back signal decisions
# 4. Signs responses using RSA private key

import socket
import json
from congestion import analyze_traffic
from crypto_utils import load_private_key, sign_data

UDP_PORT = 5005

# Load server private key (used for signing)
private_key = load_private_key()

# Create UDP socket
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

# Bind server to port
sock.bind(("0.0.0.0", UDP_PORT))

print("[SERVER] Multi-intersection server running...")

while True:
    # Receive data from client
    data, addr = sock.recvfrom(4096)

    message = json.loads(data.decode())

    intersection_id = message["intersection_id"]
    vehicle_count = message["vehicle_count"]

    print(f"[SERVER] {intersection_id} | Vehicles: {vehicle_count}")

    # Get traffic decision
    decision = analyze_traffic(vehicle_count)

    # Build complete response FIRST (important for signing consistency)
    decision_full = {
        "intersection_id": intersection_id,
        "signal": decision["signal"],
        "duration": decision["duration"],
        "reason": decision["reason"]
    }

    # Convert to deterministic JSON (critical for signature match)
    decision_bytes = json.dumps(
        decision_full,
        sort_keys=True,
        separators=(',', ':')
    ).encode()

    # Sign the message
    signature = sign_data(private_key, decision_bytes)

    # Create final packet
    packet = json.dumps({
        "data": decision_full,
        "signature": signature.hex()
    })

    # Send response back to client
    sock.sendto(packet.encode(), addr)