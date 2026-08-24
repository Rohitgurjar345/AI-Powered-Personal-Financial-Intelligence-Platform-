def dedupe(transactions: list) -> list:
    """Removes transactions with a duplicate transaction_id (same date, raw
    narration, amount, and source file — catches re-uploaded/overlapping
    statement periods)."""
    seen = set()
    result = []
    for t in transactions:
        if t.transaction_id in seen:
            continue
        seen.add(t.transaction_id)
        result.append(t)
    return result
