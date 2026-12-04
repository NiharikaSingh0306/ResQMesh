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

    node.close()