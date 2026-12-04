
import time
from dataclasses import dataclass
from backend.network.packet import Packet, PacketType

@dataclass
class Neighbor:
    node_id: str
    address: tuple[str, int]
    last_seen: float


class NeighborTable:
    def __init__(self, timeout: float = 10.0):
        self.timeout = timeout
        self.neighbors: dict[str, Neighbor] = {}

    def update(self, node_id: str, address: tuple[str, int]) -> None:
        self.neighbors[node_id] = Neighbor(
            node_id=node_id,
            address=address,
            last_seen=time.monotonic(),
        )

    def process_heartbeat(
        self,
        packet: Packet,
        address: tuple[str, int],
    ) -> bool:
        if packet.packet_type != PacketType.HEARTBEAT:
            return False

        self.update(packet.source_id, address)
        return True

    def remove_inactive(self) -> list[str]:
        current_time = time.monotonic()
        inactive_nodes = []

        for node_id, neighbor in list(self.neighbors.items()):
            if current_time - neighbor.last_seen > self.timeout:
                inactive_nodes.append(node_id)
                del self.neighbors[node_id]

        return inactive_nodes

    def get_neighbors(self) -> list[Neighbor]:
        self.remove_inactive()
        return list(self.neighbors.values())
