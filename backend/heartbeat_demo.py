
import sys
import time
from backend.network.heartbeat import HeartbeatService


node_id = sys.argv[1] if len(sys.argv) > 1 else "NODE_A"

service = HeartbeatService(node_id=node_id)

try:
    service.start()

    print(f"{node_id} heartbeat service started.")
    print("Listening for nearby ResQMesh nodes...")
    print("Press Ctrl+C to stop.\n")

    while True:
        time.sleep(2)

        neighbors = service.get_neighbors()

        print(f"\nActive neighbors: {len(neighbors)}")

        for neighbor in neighbors:
            print(
                f"  {neighbor.node_id} "
                f"at {neighbor.address}"
            )

except KeyboardInterrupt:
    print("\nStopping heartbeat service...")

finally:
    service.stop()
    print("Service stopped.")
