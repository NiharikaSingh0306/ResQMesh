import time

class DuplicateTracker:
    def __init__(self, cache_timeout: float = 60.0):
        self.cache_timeout = cache_timeout
        self.seen_packets: dict[str, float] = {}

    def is_duplicate(self, message_id: str) -> bool:
        now = time.monotonic()

        # Remove expired packet IDs
        expired_ids = [
            packet_id
            for packet_id, timestamp in self.seen_packets.items()
            if now - timestamp > self.cache_timeout
        ]

        for packet_id in expired_ids:
            del self.seen_packets[packet_id]

        if message_id in self.seen_packets:
            return True

        self.seen_packets[message_id] = now
        return False