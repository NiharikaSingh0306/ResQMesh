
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


import pytest
import json

def test_packet_rejects_negative_ttl():
    packet = Packet(
        source_id="NODE_A",
        destination_id="NODE_B",
        packet_type=PacketType.DATA,
        payload="Emergency",
        ttl=-1,
    )

    with pytest.raises(ValueError):
        packet.validate()


def test_packet_rejects_negative_sequence_number():
    packet = Packet(
        source_id="NODE_A",
        destination_id="NODE_B",
        packet_type=PacketType.DATA,
        payload="Emergency",
        sequence_number=-1,
    )

    with pytest.raises(ValueError):
        packet.validate()


def test_packet_rejects_empty_source_id():
    packet = Packet(
        source_id="",
        destination_id="NODE_B",
        packet_type=PacketType.DATA,
        payload="Emergency",
    )

    with pytest.raises(ValueError):
        packet.validate()


def test_packet_rejects_empty_destination_id():
    packet = Packet(
        source_id="NODE_A",
        destination_id="",
        packet_type=PacketType.DATA,
        payload="Emergency",
    )

    with pytest.raises(ValueError):
        packet.validate()


def test_packet_rejects_malformed_json():
    with pytest.raises((ValueError, json.JSONDecodeError)):
        Packet.deserialize(b"{invalid json}")


def test_packet_rejects_missing_fields():
    with pytest.raises((ValueError, KeyError)):
        Packet.deserialize(b'{"source_id": "NODE_A"}')


def test_deserialize_rejects_negative_ttl():
    data = {
        "message_id": "msg-1",
        "source_id": "NODE_A",
        "destination_id": "NODE_B",
        "packet_type": "DATA",
        "payload": "Emergency",
        "ttl": -1,
        "sequence_number": 1,
    }

    with pytest.raises(ValueError):
        Packet.deserialize(json.dumps(data).encode("utf-8"))


def test_deserialize_rejects_invalid_packet_type():
    data = {
        "message_id": "msg-1",
        "source_id": "NODE_A",
        "destination_id": "NODE_B",
        "packet_type": "INVALID",
        "payload": "Emergency",
        "ttl": 5,
        "sequence_number": 1,
    }

    with pytest.raises(ValueError):
        Packet.deserialize(json.dumps(data).encode("utf-8"))


def test_deserialize_rejects_negative_sequence_number():
    data = {
        "message_id": "msg-1",
        "source_id": "NODE_A",
        "destination_id": "NODE_B",
        "packet_type": "DATA",
        "payload": "Emergency",
        "ttl": 5,
        "sequence_number": -1,
    }

    with pytest.raises(ValueError):
        Packet.deserialize(json.dumps(data).encode("utf-8"))

