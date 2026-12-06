from backend.network.node import Node
from backend.network.packet import Packet, PacketType

def test_packet_for_destination_is_delivered():
    node = Node("NODE_B", "127.0.0.1", 0)

    packet = Packet(
        source_id="NODE_A",
        destination_id="NODE_B",
        packet_type=PacketType.DATA,
        payload="Emergency message",
    )

    result = node.process_received_packet(packet, ("127.0.0.1", 5000))

    assert result is packet
    node.close()


def test_duplicate_packet_is_dropped():
    node = Node("NODE_B", "127.0.0.1", 0)

    packet = Packet(
        source_id="NODE_A",
        destination_id="NODE_C",
        packet_type=PacketType.DATA,
        payload="Emergency message",
        message_id="duplicate-test",
    )

    first_result = node.process_received_packet(
        packet, ("127.0.0.1", 5000)
    )
    second_result = node.process_received_packet(
        packet, ("127.0.0.1", 5000)
    )

    assert first_result is None
    assert second_result is None

    node.close()


def test_packet_with_zero_ttl_is_dropped():
    node = Node("NODE_B", "127.0.0.1", 0)

    packet = Packet(
        source_id="NODE_A",
        destination_id="NODE_C",
        packet_type=PacketType.DATA,
        payload="Emergency message",
        ttl=0,
    )

    result = node.process_received_packet(packet, ("127.0.0.1", 5000))

    assert result is None
    node.close()

def test_packet_is_forwarded_to_neighbor(monkeypatch):
    node = Node("NODE_B", "127.0.0.1", 0)

    neighbor_address = ("127.0.0.1", 5002)
    sender_address = ("127.0.0.1", 5001)

    node.add_neighbor("NODE_C", neighbor_address)

    forwarded_packets = []

    def mock_send_packet(packet, address):
        forwarded_packets.append((packet, address))

    monkeypatch.setattr(node, "send_packet", mock_send_packet)

    packet = Packet(
        source_id="NODE_A",
        destination_id="NODE_C",
        packet_type=PacketType.DATA,
        payload="Emergency message",
        ttl=5,
        message_id="forward-test",
    )

    node.process_received_packet(packet, sender_address)

    assert len(forwarded_packets) == 1
    assert forwarded_packets[0][1] == neighbor_address
    assert forwarded_packets[0][0].ttl == 4

    #og packet must remain unchanged
    assert packet.ttl == 5

    #forwarding should use a separate packet obj
    assert forwarded_packets[0][0] is not packet

    # forwarded copy must retain the original message ID
    assert forwarded_packets[0][0].message_id == packet.message_id

    node.close()

def test_heartbeat_discovered_neighbor_is_used_for_forwarding(
    monkeypatch,
):
    from backend.network.heartbeat import HeartbeatService

    node = Node("NODE_B", "127.0.0.1", 0)

    discovered_address = ("127.0.0.1", 5002)
    sender_address = ("127.0.0.1", 5001)

    # Create a heartbeat service using the node's neighbor table.
    heartbeat = HeartbeatService(
        node_id=node.node_id,
        listen_port=0,
        neighbor_table=node.neighbor_table,
    )
    node.heartbeat_service = heartbeat

    forwarded_packets = []

    def mock_send_packet(packet, address):
        forwarded_packets.append((packet, address))

    monkeypatch.setattr(node, "send_packet", mock_send_packet)

    try:
        # Simulate receiving a heartbeat from NODE_C.
        heartbeat_packet = Packet(
            source_id="NODE_C",
            destination_id="BROADCAST",
            packet_type=PacketType.HEARTBEAT,
            payload="alive",
        )

        heartbeat.neighbor_table.process_heartbeat(
            heartbeat_packet,
            discovered_address,
        )

        # Send a data packet that should be forwarded to NODE_C.
        data_packet = Packet(
            source_id="NODE_A",
            destination_id="NODE_C",
            packet_type=PacketType.DATA,
            payload="Emergency message",
            ttl=5,
            message_id="heartbeat-forward-test",
        )

        node.process_received_packet(data_packet, sender_address)

        assert len(forwarded_packets) == 1
        assert forwarded_packets[0][1] == discovered_address
        assert forwarded_packets[0][0].ttl == 4

    finally:
        node.close()

def test_three_node_udp_forwarding():
    node_a = Node("NODE_A", "127.0.0.1", 0)
    node_b = Node("NODE_B", "127.0.0.1", 0)
    node_c = Node("NODE_C", "127.0.0.1", 0)

    try:
        # Configure the route: A -> B -> C
        node_a.add_neighbor("NODE_B", node_b.address)
        node_b.add_neighbor("NODE_A", node_a.address)
        node_b.add_neighbor("NODE_C", node_c.address)
        node_c.add_neighbor("NODE_B", node_b.address)

        packet = Packet(
            source_id="NODE_A",
            destination_id="NODE_C",
            packet_type=PacketType.DATA,
            payload="Emergency message through the mesh",
            ttl=5,
            message_id="three-node-test",
        )

        # A sends the packet to B.
        node_a.send_packet(packet, node_b.address)

        # B receives and processes it.
        received_at_b, sender_address = node_b.receive_packet(
            timeout=2.0
        )

        node_b.process_received_packet(
            received_at_b,
            sender_address,
        )

        # C receives the forwarded packet.
        received_at_c, _ = node_c.receive_packet(
            timeout=2.0
        )

        assert received_at_c.source_id == "NODE_A"
        assert received_at_c.destination_id == "NODE_C"
        assert received_at_c.payload == (
            "Emergency message through the mesh"
        )
        assert received_at_c.ttl == 4

    finally:
        node_a.close()
        node_b.close()
        node_c.close()

def test_udp_forwarding_uses_heartbeat_discovered_neighbor():
    from backend.network.heartbeat import HeartbeatService

    node_a = Node("NODE_A", "127.0.0.1", 0)
    node_b = Node("NODE_B", "127.0.0.1", 0)
    node_c = Node("NODE_C", "127.0.0.1", 0)

    heartbeat = None

    try:
        # A knows how to reach the relay B.
        node_a.add_neighbor("NODE_B", node_b.address)

        # B's heartbeat service shares B's forwarding table.
        heartbeat = HeartbeatService(
            node_id=node_b.node_id,
            listen_port=0,
            neighbor_table=node_b.neighbor_table,
        )

        # Simulate B discovering C through a heartbeat.
        heartbeat_packet = Packet(
            source_id="NODE_C",
            destination_id="BROADCAST",
            packet_type=PacketType.HEARTBEAT,
            payload="alive",
        )

        heartbeat.neighbor_table.process_heartbeat(
            heartbeat_packet,
            node_c.address,
        )

        # A sends data to B.
        packet = Packet(
            source_id="NODE_A",
            destination_id="NODE_C",
            packet_type=PacketType.DATA,
            payload="ResQMesh discovery-based forwarding",
            ttl=5,
            message_id="discovery-udp-test",
        )

        node_a.send_packet(packet, node_b.address)

        # B receives and forwards using its discovered neighbor.
        received_at_b, sender_address = node_b.receive_packet(
            timeout=2.0
        )

        node_b.process_received_packet(
            received_at_b,
            sender_address,
        )

        # C receives the forwarded packet over UDP.
        received_at_c, _ = node_c.receive_packet(timeout=2.0)

        assert received_at_c.source_id == "NODE_A"
        assert received_at_c.destination_id == "NODE_C"
        assert received_at_c.payload == (
            "ResQMesh discovery-based forwarding"
        )
        assert received_at_c.ttl == 4

    finally:
        if heartbeat is not None:
            heartbeat.stop()

        node_a.close()
        node_b.close()
        node_c.close()

def test_packet_is_forwarded_to_all_neighbors_except_sender(
    monkeypatch,
):
    node = Node("NODE_B", "127.0.0.1", 0)

    sender_address = ("127.0.0.1", 5001)
    neighbor_c = ("127.0.0.1", 5002)
    neighbor_d = ("127.0.0.1", 5003)

    node.add_neighbor("NODE_A", sender_address)
    node.add_neighbor("NODE_C", neighbor_c)
    node.add_neighbor("NODE_D", neighbor_d)

    forwarded_packets = []

    def mock_send_packet(packet, address):
        forwarded_packets.append((packet, address))

    monkeypatch.setattr(node, "send_packet", mock_send_packet)

    packet = Packet(
        source_id="NODE_A",
        destination_id="NODE_D",
        packet_type=PacketType.DATA,
        payload="Emergency broadcast",
        ttl=5,
        message_id="multi-neighbor-test",
    )

    try:
        node.process_received_packet(packet, sender_address)

        forwarded_addresses = {
            address for _, address in forwarded_packets
        }

        assert forwarded_addresses == {neighbor_c, neighbor_d}
        assert len(forwarded_packets) == 2

        for forwarded_packet, _ in forwarded_packets:
            assert forwarded_packet.ttl == 4
            assert forwarded_packet.message_id == packet.message_id
            assert forwarded_packet is not packet

        assert packet.ttl == 5

    finally:
        node.close()

def test_broadcast_is_delivered_locally_and_forwarded(
    monkeypatch,
):
    node = Node("NODE_B", "127.0.0.1", 0)

    sender_address = ("127.0.0.1", 5001)
    neighbor_address = ("127.0.0.1", 5002)

    node.add_neighbor("NODE_A", sender_address)
    node.add_neighbor("NODE_C", neighbor_address)

    forwarded_packets = []

    def mock_send_packet(packet, address):
        forwarded_packets.append((packet, address))

    monkeypatch.setattr(node, "send_packet", mock_send_packet)

    packet = Packet(
        source_id="NODE_A",
        destination_id="BROADCAST",
        packet_type=PacketType.DATA,
        payload="Emergency broadcast",
        ttl=5,
        message_id="broadcast-test",
    )

    try:
        result = node.process_received_packet(
            packet,
            sender_address,
        )

        # Broadcast is delivered locally.
        assert result is packet

        # Broadcast is relayed to eligible neighbors.
        assert len(forwarded_packets) == 1
        assert forwarded_packets[0][1] == neighbor_address

        forwarded_packet = forwarded_packets[0][0]

        assert forwarded_packet.ttl == 4
        assert forwarded_packet.message_id == packet.message_id
        assert forwarded_packet is not packet

        # The received packet remains unchanged.
        assert packet.ttl == 5

    finally:
        node.close()

def test_duplicate_broadcast_is_not_relayed_twice(monkeypatch):
    node = Node("NODE_D", "127.0.0.1", 0)

    sender_b = ("127.0.0.1", 5002)
    sender_c = ("127.0.0.1", 5003)
    neighbor_e = ("127.0.0.1", 5004)

    node.add_neighbor("NODE_E", neighbor_e)

    forwarded_packets = []

    def mock_send_packet(packet, address):
        forwarded_packets.append((packet, address))

    monkeypatch.setattr(node, "send_packet", mock_send_packet)

    packet = Packet(
        source_id="NODE_A",
        destination_id="BROADCAST",
        packet_type=PacketType.DATA,
        payload="Emergency broadcast",
        ttl=5,
        message_id="duplicate-broadcast-test",
    )

    try:
        # First copy arrives through B.
        first_result = node.process_received_packet(
            packet,
            sender_b,
        )

        # Same message arrives through C.
        duplicate_packet = Packet(
            source_id=packet.source_id,
            destination_id=packet.destination_id,
            packet_type=packet.packet_type,
            payload=packet.payload,
            ttl=packet.ttl,
            message_id=packet.message_id,
        )

        second_result = node.process_received_packet(
            duplicate_packet,
            sender_c,
        )

        assert first_result is packet
        assert second_result is None

        # Only the first copy should be relayed.
        assert len(forwarded_packets) == 1
        assert forwarded_packets[0][1] == neighbor_e

    finally:
        node.close()


def test_packet_with_ttl_one_is_not_forwarded(monkeypatch):
    node = Node("NODE_B", "127.0.0.1", 0)

    neighbor_address = ("127.0.0.1", 5002)
    sender_address = ("127.0.0.1", 5001)

    node.add_neighbor("NODE_C", neighbor_address)

    forwarded_packets = []

    def mock_send_packet(packet, address):
        forwarded_packets.append((packet, address))

    monkeypatch.setattr(node, "send_packet", mock_send_packet)

    packet = Packet(
        source_id="NODE_A",
        destination_id="NODE_D",
        packet_type=PacketType.DATA,
        payload="Emergency message",
        ttl=1,
        message_id="ttl-one-test",
    )

    result = node.process_received_packet(packet, sender_address)

    assert result is None
    assert forwarded_packets == []
    assert packet.ttl == 1

    node.close()
