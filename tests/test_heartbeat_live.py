from backend.network.packet import Packet, PacketType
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


def test_neighbor_removed_after_heartbeat_stops():
    port = get_available_port()

    node_a = HeartbeatService(
        node_id="NODE_A",
        listen_port=port,
        interval=0.2,
        neighbor_timeout=1.0,
    )

    node_b = HeartbeatService(
        node_id="NODE_B",
        listen_port=port,
        interval=0.2,
        neighbor_timeout=1.0,
    )

    try:
        node_a.start()
        node_b.start()

        # Wait for NODE_A to discover NODE_B.
        discovery_deadline = time.monotonic() + 3.0

        while time.monotonic() < discovery_deadline:
            if any(
                neighbor.node_id == "NODE_B"
                for neighbor in node_a.get_neighbors()
            ):
                break

            time.sleep(0.1)

        assert any(
            neighbor.node_id == "NODE_B"
            for neighbor in node_a.get_neighbors()
        ), "NODE_A did not discover NODE_B"

        # Stop NODE_B so it no longer sends heartbeats.
        node_b.stop()

        # Wait for NODE_A's neighbor timeout to expire.
        timeout_deadline = time.monotonic() + 2.0

        while time.monotonic() < timeout_deadline:
            if not any(
                neighbor.node_id == "NODE_B"
                for neighbor in node_a.get_neighbors()
            ):
                break

            time.sleep(0.1)

        assert not any(
            neighbor.node_id == "NODE_B"
            for neighbor in node_a.get_neighbors()
        ), "NODE_A did not remove inactive NODE_B"

    finally:
        node_a.stop()
        node_b.stop()


def test_malformed_heartbeat_does_not_stop_receiver():
    port = get_available_port()

    service = HeartbeatService(
        node_id="NODE_A",
        listen_port=port,
        interval=10.0,
        neighbor_timeout=3.0,
    )

    sender = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

    try:
        service.start()

        #send malformed JSON to the heartbeat receiver.
        sender.sendto(b"{invalid json}", ("127.0.0.1", port))

        time.sleep(0.2)

        #send a valid heartbeat after the malformed packet.
        heartbeat = Packet(
            source_id="NODE_B",
            destination_id="BROADCAST",
            packet_type=PacketType.HEARTBEAT,
            payload="alive",
        )

        sender.sendto(
            heartbeat.serialize(),
            ("127.0.0.1", port),
        )

        #receiver should continue processing packets.
        deadline = time.monotonic() + 2.0

        while time.monotonic() < deadline:
            if any(
                neighbor.node_id == "NODE_B"
                for neighbor in service.get_neighbors()
            ):
                break

            time.sleep(0.05)

        assert any(
            neighbor.node_id == "NODE_B"
            for neighbor in service.get_neighbors()
        ), "Receiver stopped after receiving malformed heartbeat"

    finally:
        sender.close()
        service.stop()


