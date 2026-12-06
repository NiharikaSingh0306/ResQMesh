@'
# ResQMesh

ResQMesh is a software-based disaster communication mesh network prototype designed to explore how nodes can exchange messages when centralized communication infrastructure is unavailable.

The project uses UDP communication, neighbor discovery, and packet forwarding to simulate a multi-hop network.

## Motivation

During disasters, cellular networks and internet connectivity may become unreliable or unavailable. ResQMesh explores a decentralized communication approach in which nodes can relay messages through neighboring nodes.

## Current Features

- UDP-based packet transport
- Heartbeat-based neighbor discovery
- Neighbor table with inactive-node expiration
- Multi-hop packet forwarding
- TTL-based forwarding limits
- Duplicate packet suppression
- Broadcast message forwarding
- Alternate-path delivery in a simulated mesh
- Forwarding resilience when a send to one neighbor raises an `OSError`

## Architecture

The network is organized into modular components:

| Component | Responsibility |
|---|---|
| `Node` | Coordinates packet processing and forwarding |
| `UDPTransport` | Sends and receives packets over UDP |
| `Packet` | Defines the packet structure and serialization |
| `NeighborTable` | Tracks known neighbors and their activity |
| `HeartbeatService` | Discovers and maintains neighboring nodes |
| `DuplicateTracker` | Prevents repeated processing of packets |

## Network Simulation

The project includes tests for multi-hop communication and a four-node diamond topology.

In the diamond topology, a message can travel from the source to the destination through either of two intermediate nodes. This helps test alternate-path delivery when one node is unavailable.

## Tech Stack

- Python
- UDP sockets
- `pytest`
- `uv` for environment and dependency management

## Setup

Clone the repository and enter the project directory:

```bash
git clone <your-repository-url>
cd ResQMesh