
import socket
from backend.network.packet import Packet

class UDPTransport:
    def __init__(self, host: str, port: int):
        self.socket = socket.socket(
            socket.AF_INET,
            socket.SOCK_DGRAM
        )

        self.socket.bind((host, port))
    def send_packet(self, packet: Packet, address: tuple[str, int]) -> None:
        data = packet.serialize()
        self.socket.sendto(data, address)

    def receive_packet(self, timeout: float | None = None) -> tuple[Packet, tuple[str, int]]:
        self.socket.settimeout(timeout)

        data, sender_address = self.socket.recvfrom(65507)

        packet = Packet.deserialize(data)

        return packet, sender_address

    def close(self) -> None:
        self.socket.close()
