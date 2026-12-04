
from backend.network.neighbours import NeighborTable
from backend.network.packet import Packet, PacketType


def test_heartbeat_adds_neighbor():
    table = NeighborTable()

    heartbeat = Packet(
        source_id="NODE_A",
        destination_id="BROADCAST",
        packet_type=PacketType.HEARTBEAT,
        payload="alive",
    )

    address = ("127.0.0.1", 5001)
    processed = table.process_heartbeat(heartbeat, address)

    assert processed is True
    assert len(table.get_neighbors()) == 1

    neighbor = table.get_neighbors()[0]

    assert neighbor.node_id == "NODE_A"
    assert neighbor.address == address


def test_non_heartbeat_packet_is_ignored():
    table = NeighborTable()

    packet = Packet(
        source_id="NODE_A",
        destination_id="NODE_B",
        packet_type=PacketType.DATA,
        payload="Hello",
    )

    processed = table.process_heartbeat(
        packet,
        ("127.0.0.1", 5001),
    )

    assert processed is False
    assert len(table.get_neighbors()) == 0
