
from backend.network.packet import Packet, PacketType
from backend.network.transport import UDPTransport


def test_udp_packet_delivery():
    #receiver binds to an available local port.
    receiver = UDPTransport("127.0.0.1", 0)
    # port 0 lets the operating system choose a free port.
    receiver_address = receiver.socket.getsockname()

    sender = UDPTransport("127.0.0.1", 0)

    packet = Packet(
        source_id="NODE_A",
        destination_id="NODE_B",
        packet_type=PacketType.DATA,
        payload="Emergency message",
        ttl=5,
        sequence_number=1,
    )

    try:
        sender.send_packet(packet, receiver_address)

        received_packet, sender_address = receiver.receive_packet(
            timeout=2.0
        )

        assert received_packet.message_id == packet.message_id
        assert received_packet.source_id == "NODE_A"
        assert received_packet.destination_id == "NODE_B"
        assert received_packet.payload == "Emergency message"
        assert received_packet.ttl == 5

    finally:
        sender.close()
        receiver.close()
