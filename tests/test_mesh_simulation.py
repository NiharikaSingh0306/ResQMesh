
import time

from backend.network.node import Node
from backend.network.packet import Packet, PacketType


def test_four_node_mesh_recovers_through_alternate_path():
    node_a = Node("NODE_A", "127.0.0.1", 0)
    node_b = Node("NODE_B", "127.0.0.1", 0)
    node_c = Node("NODE_C", "127.0.0.1", 0)
    node_d = Node("NODE_D", "127.0.0.1", 0)

    nodes = [node_a, node_b, node_c, node_d]

    try:
        # Diamond topology:
        #
        #       A
        #      / \
        #     B   C
        #      \ /
        #       D

        node_a.add_neighbor("NODE_B", node_b.address)
        node_a.add_neighbor("NODE_C", node_c.address)

        node_b.add_neighbor("NODE_A", node_a.address)
        node_b.add_neighbor("NODE_D", node_d.address)

        node_c.add_neighbor("NODE_A", node_a.address)
        node_c.add_neighbor("NODE_D", node_d.address)

        node_d.add_neighbor("NODE_B", node_b.address)
        node_d.add_neighbor("NODE_C", node_c.address)

        # Simulate NODE_B becoming inactive.
        node_a.neighbor_table.neighbors["NODE_B"].last_seen = (
            time.monotonic() - 20
        )

        # Confirm the stale neighbor is removed.
        active_neighbors = node_a.neighbor_table.get_neighbors()

        assert all(
            neighbor.node_id != "NODE_B"
            for neighbor in active_neighbors
        )

        packet = Packet(
            source_id="NODE_A",
            destination_id="NODE_D",
            packet_type=PacketType.DATA,
            payload="Emergency message",
            ttl=5,
            message_id="mesh-recovery-test",
        )

        # A forwards through its remaining active neighbor, C.
        node_a.process_received_packet(
            packet,
            ("127.0.0.1", 65500),
        )

        # C receives and forwards to D.
        received_at_c, sender_address = node_c.receive_packet(
            timeout=2.0
        )

        node_c.process_received_packet(
            received_at_c,
            sender_address,
        )

        # D receives the packet through the alternate path.
        received_at_d, _ = node_d.receive_packet(
            timeout=2.0
        )

        assert received_at_d.destination_id == "NODE_D"
        assert received_at_d.payload == "Emergency message"
        assert received_at_d.ttl == 3

    finally:
        for node in nodes:
            node.close()

import time

from backend.network.node import Node
from backend.network.packet import Packet, PacketType


def test_four_node_mesh_recovers_through_alternate_path():
    node_a = Node("NODE_A", "127.0.0.1", 0)
    node_b = Node("NODE_B", "127.0.0.1", 0)
    node_c = Node("NODE_C", "127.0.0.1", 0)
    node_d = Node("NODE_D", "127.0.0.1", 0)
    nodes = [node_a, node_b, node_c, node_d]

    try:
        # Diamond topology
        #       A
        #      / \
        #     B   C
        #      \ /
        #       D

        node_a.add_neighbor("NODE_B", node_b.address)
        node_a.add_neighbor("NODE_C", node_c.address)

        node_b.add_neighbor("NODE_A", node_a.address)
        node_b.add_neighbor("NODE_D", node_d.address)

        node_c.add_neighbor("NODE_A", node_a.address)
        node_c.add_neighbor("NODE_D", node_d.address)

        node_d.add_neighbor("NODE_B", node_b.address)
        node_d.add_neighbor("NODE_C", node_c.address)

        # Simulate NODE_B going offline.
        node_b.close()

        packet = Packet(
            source_id="NODE_A",
            destination_id="NODE_D",
            packet_type=PacketType.DATA,
            payload="Emergency message",
            ttl=5,
            message_id="mesh-recovery-test",
        )

        # A forwards through its remaining active neighbor, C.
        node_a.process_received_packet(
            packet,
            ("127.0.0.1", 65500),
        )

        # C receives and forwards to D.
        received_at_c, sender_address = node_c.receive_packet(
            timeout=2.0
        )

        node_c.process_received_packet(
            received_at_c,
            sender_address,
        )

        # D receives the packet through the alternate path.
        received_at_d, _ = node_d.receive_packet(
            timeout=2.0
        )

        assert received_at_d.destination_id == "NODE_D"
        assert received_at_d.payload == "Emergency message"
        assert received_at_d.ttl == 3

    finally:
        for node in nodes:
            node.close()

def test_forwarding_continues_after_neighbor_send_failure():
    node_a = Node("NODE_A", "127.0.0.1", 0)
    node_b = Node("NODE_B", "127.0.0.1", 0)
    node_c = Node("NODE_C", "127.0.0.1", 0)

    try:
        node_a.add_neighbor("NODE_B", node_b.address)
        node_a.add_neighbor("NODE_C", node_c.address)

        attempted_addresses = []

        def fake_send(packet, address):
            attempted_addresses.append(address)

            if address == node_b.address:
                raise OSError("Simulated send failure")

        node_a.send_packet = fake_send

        packet = Packet(
            source_id="NODE_X",
            destination_id="NODE_D",
            packet_type=PacketType.DATA,
            payload="Emergency message",
            ttl=5,
            message_id="send-failure-test",
        )

        node_a.process_received_packet(
            packet,
            ("127.0.0.1", 65500),
        )

        assert node_b.address in attempted_addresses
        assert node_c.address in attempted_addresses

    finally:
        node_a.close()
        node_b.close()
        node_c.close()
