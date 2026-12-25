from foodlife.batches import review_batches

def test_batch_review_keeps_invalid_records():
    rows=review_batches([{"batch_id":"A","observations":[]},{"batch_id":"B","observations":[{"timestamp":"2026-01-01T00:00:00Z","temperature_c":10},{"timestamp":"2026-01-01T01:00:00Z","temperature_c":10}]}],4,2,6)
    assert rows[0]["status"]=="insufficient_or_invalid_data"
    assert rows[1]["status"]=="review_required"
