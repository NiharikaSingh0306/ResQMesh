
import socket
import threading
import time
from backend.network.neighbours import NeighborTable
from backend.network.packet import Packet, PacketType

class HeartbeatService:
    def __init__(
        self,
        node_id: str,
        listen_port: int = 37020,
        interval: float = 2.0,
        neighbor_timeout: float = 7.0,
        neighbor_table: NeighborTable | None=None,
    ):
        self.node_id = node_id
        self.listen_port = listen_port
        self.interval = interval

        self.neighbor_table = (
            neighbor_table
            if neighbor_table is not None
            else NeighborTable(timeout=neighbor_timeout)
        )
        self.socket = socket.socket(
            socket.AF_INET,
            socket.SOCK_DGRAM,
        )

        self.socket.setsockopt(
            socket.SOL_SOCKET,
            socket.SO_REUSEADDR,
            1,
        )
        self.socket.setsockopt(
            socket.SOL_SOCKET,
            socket.SO_BROADCAST,
            1,
        )

        self.socket.bind(("0.0.0.0", listen_port))
        self.socket.settimeout(0.5)

        self.running = threading.Event()
        self.receiver_thread = None
        self.sender_thread = None

    def send_heartbeat(self) -> None:
        packet = Packet(
            source_id=self.node_id,
            destination_id="BROADCAST",
            packet_type=PacketType.HEARTBEAT,
            payload="alive",
        )

        self.socket.sendto(
            packet.serialize(),
            ("255.255.255.255", self.listen_port),
        )

    def _receive_loop(self) -> None:
        while self.running.is_set():
            try:
                data, address = self.socket.recvfrom(65507)
                try:
                     packet = Packet.deserialize(data)
                except (ValueError, KeyError, TypeError):
                 #ignore malformed packets and keep the receiver alive.
                    continue

                # Ignore our own heartbeat.
                if packet.source_id == self.node_id:
                    continue

                self.neighbor_table.process_heartbeat(
                    packet,
                    address,
                )

            except socket.timeout:
                pass

            except OSError:
                if self.running.is_set():
                    raise

            self.neighbor_table.remove_inactive()

    def _send_loop(self) -> None:
        while self.running.is_set():
            self.send_heartbeat()
            time.sleep(self.interval)

    def start(self) -> None:
        self.running.set()

        self.receiver_thread = threading.Thread(
            target=self._receive_loop,
            daemon=True,
        )
        self.sender_thread = threading.Thread(
            target=self._send_loop,
            daemon=True,
        )

        self.receiver_thread.start()
        self.sender_thread.start()

    def stop(self) -> None:
        self.running.clear()
        self.socket.close()

    def get_neighbors(self):
        return self.neighbor_table.get_neighbors()
