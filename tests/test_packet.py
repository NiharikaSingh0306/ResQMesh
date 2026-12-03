
from backend.network.packet import Packet, PacketType

def test_packet_serialization():
    packet = Packet(
        source_id="NODE_A",
        destination_id="NODE_B",
        packet_type=PacketType.DATA,
        payload="Emergency: Need medical assistance",
        ttl=5,
        sequence_number=1,
    )

    serialized = packet.serialize()
    restored = Packet.deserialize(serialized)

    assert restored.message_id == packet.message_id
    assert restored.source_id == "NODE_A"
    assert restored.destination_id == "NODE_B"
    assert restored.packet_type == PacketType.DATA
    assert restored.payload == "Emergency: Need medical assistance"
    assert restored.ttl == 5
    assert restored.sequence_number == 1
