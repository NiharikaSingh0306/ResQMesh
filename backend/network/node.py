from backend.network.packet import Packet
from backend.network.transport import UDPTransport
from backend.network.neighbours import NeighborTable
from backend.network.duplicate_tracker import DuplicateTracker

class Node:
    def __init__(self, node_id: str, host: str, port: int):
        self.node_id = node_id
        self.transport = UDPTransport(host, port)

        self.address = self.transport.socket.getsockname()

        self.neighbor_table = NeighborTable()
        self.duplicate_tracker = DuplicateTracker()

    def add_neighbor(
        self,
        neighbor_id: str,
        neighbor_address: tuple[str, int],
    ) -> None:
        """Register a neighbor for packet forwarding."""
        self.neighbor_table.update(neighbor_id, neighbor_address)

    def send_packet(
        self,
        packet: Packet,
        destination_address: tuple[str, int],
    ) -> None:
        self.transport.send_packet(packet, destination_address)

    def receive_packet(
        self,
        timeout: float | None = None,
    ) -> tuple[Packet, tuple[str, int]]:
        return self.transport.receive_packet(timeout)

    def process_received_packet(
        self,
        packet: Packet,
        sender_address: tuple[str, int],
    ) -> Packet | None:
        """Process a packet and forward it when necessary."""

        # ignore packets that the node has already processed
        if self.duplicate_tracker.is_duplicate(packet.message_id):
            return None

        # drop packets whose TTL has expired
        if packet.ttl <= 0:
            return None

        # check whether this packet is intended for this node
        is_for_this_node = packet.destination_id == self.node_id
        is_broadcast = packet.destination_id == "BROADCAST"

        # Broadcast packets are delivered locally and relayed.
        # Packets addressed to this node are delivered but not relayed.
        if is_for_this_node:
            return packet

        # Don't relay packets that have reached their destination.
        # Broadcast packets are the exception.
        if not is_broadcast:
            should_forward = True
        else:
            should_forward = True

        if should_forward and packet.ttl > 1:
            packet.ttl -= 1

            for neighbor in self.neighbor_table.get_neighbors():
                # Don't send the packet back to the node it came from.
                if neighbor.address == sender_address:
                    continue

                self.send_packet(packet, neighbor.address)

        # Return broadcast packets for local delivery.
        if is_broadcast:
            return packet

        # This node is not the destination.
        return None

    def close(self) -> None:
        self.transport.close()