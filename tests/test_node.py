
from backend.network.node import Node
from backend.network.packet import Packet, PacketType

def test_node_to_node_communication():
    node_a = Node("NODE_A", "127.0.0.1", 0)
    node_b = Node("NODE_B", "127.0.0.1", 0)

    packet = Packet(
        source_id=node_a.node_id,
        destination_id=node_b.node_id,
        packet_type=PacketType.DATA,
        payload="ResQMesh node communication",
        ttl=10,
        sequence_number=1,
    )

    try:
        node_a.send_packet(packet, node_b.address)

        received_packet, sender_address = node_b.receive_packet(
            timeout=2.0
        )

        assert received_packet.source_id == "NODE_A"
        assert received_packet.destination_id == "NODE_B"
        assert received_packet.payload == "ResQMesh node communication"
        assert received_packet.message_id == packet.message_id

    finally:
        node_a.close()
        node_b.close()
