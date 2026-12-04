
from backend.network.packet import Packet
from backend.network.transport import UDPTransport

class Node:
    def __init__(self, node_id: str, host: str, port: int):
        self.node_id = node_id
        self.transport = UDPTransport(host, port)
        # get the actual address assigned to the node.
        self.address = self.transport.socket.getsockname()

    def send_packet(self, packet: Packet, destination_address: tuple[str, int]) -> None:
        self.transport.send_packet(packet, destination_address)

    def receive_packet(self, timeout: float | None = None) -> tuple[Packet, tuple[str, int]]:
        return self.transport.receive_packet(timeout)

    def close(self) -> None:
        self.transport.close()
