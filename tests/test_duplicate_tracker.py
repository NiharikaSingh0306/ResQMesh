from backend.network.duplicate_tracker import DuplicateTracker

def test_new_packet_is_not_duplicate():
    tracker = DuplicateTracker()

    assert tracker.is_duplicate("packet-1") is False


def test_repeated_packet_is_duplicate():
    tracker = DuplicateTracker()

    tracker.is_duplicate("packet-1")

    assert tracker.is_duplicate("packet-1") is True


def test_different_packets_are_not_duplicates():
    tracker = DuplicateTracker()

    assert tracker.is_duplicate("packet-1") is False
    assert tracker.is_duplicate("packet-2") is False