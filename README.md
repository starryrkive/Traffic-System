# Smart Traffic Signal Monitoring System

## Overview

This project implements a distributed traffic signal monitoring system using UDP-based communication. Multiple clients simulate independent traffic intersections and send real-time vehicle data to a central server. The server processes this data and dynamically adjusts signal timings based on congestion levels.
To ensure message authenticity and integrity, the system uses RSA-based digital signatures. The server signs each response using a private key, and clients verify the signature using the corresponding public key.

---

## Features

- UDP-based communication for low-latency data transfer  
- Multi-client architecture simulating multiple intersections  
- Dynamic traffic signal control based on vehicle density  
- RSA digital signatures for message authentication  
- Real-time simulation with continuous updates  
- Support for multi-laptop deployment via IP configuration  

---

## System Architecture

The system follows a client-server model:

- Clients represent traffic intersections  
- Each client sends vehicle count data to the server using UDP  
- The server analyzes congestion and determines signal timing  
- The server signs the response using its private key  
- Clients verify the signature using the public key before accepting the response  

---

## Technologies Used

- Python  
- Socket Programming (UDP)  
- RSA Cryptography (cryptography library)  
- Multi-threading  

---

## How to Run
Run the following commands in the terminal in the given order

```bash
python3 generate_keys.py
python3 server.py
python3 client.py
```
---
## Security Design

The system uses RSA-based digital signatures:
- The server signs each response using its private key
- The client verifies the response using the public key
- This ensures:
  - authenticity of the message
  - protection against tampering
  - prevention of unauthorized signal control

---
## Key Concepts Demonstrated

- Distributed systems design
- Stateless communication using UDP
- Asymmetric cryptography (RSA)
- Digital signatures for authentication
- Concurrent client simulation
- Real-time system behavior

---
## Limitations

- UDP does not guarantee packet delivery
- No persistent storage of traffic data
- Single-server architecture (no failover)

---

## Future Enhancements

- Multi-server architecture with failover support
- Graphical dashboard for traffic visualization
- Emergency vehicle priority handling
- Traffic pattern analysis and prediction

---

## Team Members
- PES1UG24AM295
- PES1UG24AM289
- PES1UG24AM281

---



