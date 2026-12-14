
import json
import uuid
from dataclasses import dataclass, field
from enum import Enum


class PacketType(str, Enum):
    DATA = "DATA"
    RREQ = "RREQ"
    RREP = "RREP"
    RERR = "RERR"
    ACK = "ACK"
    HEARTBEAT="HEARTBEAT"

@dataclass
class Packet:
    source_id: str
    destination_id: str
    packet_type: PacketType
    payload: str
    ttl: int = 10
    message_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    sequence_number: int = 0

    def to_dict(self) -> dict:
        return {
            "message_id": self.message_id,
            "source_id": self.source_id,
            "destination_id": self.destination_id,
            "packet_type": self.packet_type.value,
            "payload": self.payload,
            "ttl": self.ttl,
            "sequence_number": self.sequence_number,
        }


    def validate(self) -> None:
        """Validate packet fields before transmission or processing."""

        if not isinstance(self.source_id, str) or not self.source_id.strip():
            raise ValueError("source_id cannot be empty")

        if not isinstance(self.destination_id, str) or not self.destination_id.strip():
            raise ValueError("destination_id cannot be empty")

        if not isinstance(self.packet_type, PacketType):
            raise ValueError("Invalid packet type")

        if not isinstance(self.payload, str):
            raise ValueError("payload must be a string")

        if not isinstance(self.ttl, int) or isinstance(self.ttl, bool) or self.ttl < 0:
            raise ValueError("ttl must be a non-negative integer")

        if (
            not isinstance(self.sequence_number, int)
            or isinstance(self.sequence_number, bool)
            or self.sequence_number < 0
        ):
            raise ValueError("sequence_number must be a non-negative integer")

    def serialize(self) -> bytes:
        self.validate()
        return json.dumps(self.to_dict()).encode("utf-8")

    @classmethod
    
    @classmethod
    def deserialize(cls, data: bytes) -> "Packet":
        packet_data = json.loads(data.decode("utf-8"))

        packet = cls(
            message_id=packet_data["message_id"],
            source_id=packet_data["source_id"],
            destination_id=packet_data["destination_id"],
            packet_type=PacketType(packet_data["packet_type"]),
            payload=packet_data["payload"],
            ttl=packet_data["ttl"],
            sequence_number=packet_data["sequence_number"],
        )

        packet.validate()
        return packet

