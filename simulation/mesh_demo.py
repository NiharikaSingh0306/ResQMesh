from backend.network.node import Node
from backend.network.packet import Packet, PacketType

def run_mesh_demo():
    node_a = Node("NODE_A", "127.0.0.1", 0)
    node_b = Node("NODE_B", "127.0.0.1", 0)
    node_c = Node("NODE_C", "127.0.0.1", 0)
    node_d = Node("NODE_D", "127.0.0.1", 0)

    nodes = [node_a, node_b, node_c, node_d]

    try:
        # a linear mesh:
        # NODE_A <-> NODE_B <-> NODE_C <-> NODE_D
        node_a.add_neighbor("NODE_B", node_b.address)

        node_b.add_neighbor("NODE_A", node_a.address)
        node_b.add_neighbor("NODE_C", node_c.address)

        node_c.add_neighbor("NODE_B", node_b.address)
        node_c.add_neighbor("NODE_D", node_d.address)

        node_d.add_neighbor("NODE_C", node_c.address)

        packet = Packet(
            source_id="NODE_A",
            destination_id="NODE_D",
            packet_type=PacketType.DATA,
            payload="Emergency message from NODE_A",
            ttl=10,
            message_id="mesh-demo-message",
        )

        print("NODE_A sending emergency message to NODE_D")
        node_a.send_packet(packet, node_b.address)

        # NODE_B receives and forwards to NODE_C.
        packet_at_b, sender_b = node_b.receive_packet(timeout=2.0)
        print(f"NODE_B received message from {packet_at_b.source_id}")

        node_b.process_received_packet(packet_at_b, sender_b)

        # NODE_C receives and forwards to NODE_D.
        packet_at_c, sender_c = node_c.receive_packet(timeout=2.0)
        print(f"NODE_C received message from {packet_at_c.source_id}")

        node_c.process_received_packet(packet_at_c, sender_c)

        # NODE_D receives the final message.
        packet_at_d, _ = node_d.receive_packet(timeout=2.0)

        print("\nMessage delivered successfully!")
        print(f"Destination: {packet_at_d.destination_id}")
        print(f"Payload: {packet_at_d.payload}")
        print(f"Remaining TTL: {packet_at_d.ttl}")

    finally:
        for node in nodes:
            node.close()


if __name__ == "__main__":
    run_mesh_demo()