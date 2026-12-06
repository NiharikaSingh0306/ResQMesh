
import socket
import time
from backend.network.heartbeat import HeartbeatService

def get_available_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]

def test_two_services_discover_each_other_live():
    port = get_available_port()

    node_a = HeartbeatService(
        node_id="NODE_A",
        listen_port=port,
        interval=0.2,
        neighbor_timeout=3.0,
    )

    node_b = HeartbeatService(
        node_id="NODE_B",
        listen_port=port,
        interval=0.2,
        neighbor_timeout=3.0,
    )

    try:
        node_a.start()
        node_b.start()

        deadline = time.monotonic() + 4.0

        while time.monotonic() < deadline:
            neighbors_a = node_a.get_neighbors()
            neighbors_b = node_b.get_neighbors()

            node_a_found_b = any(
                neighbor.node_id == "NODE_B"
                for neighbor in neighbors_a
            )

            node_b_found_a = any(
                neighbor.node_id == "NODE_A"
                for neighbor in neighbors_b
            )

            if node_a_found_b and node_b_found_a:
                break

            time.sleep(0.1)

        assert node_a_found_b, "NODE_A did not discover NODE_B"
        assert node_b_found_a, "NODE_B did not discover NODE_A"

    finally:
        node_a.stop()
        node_b.stop()
