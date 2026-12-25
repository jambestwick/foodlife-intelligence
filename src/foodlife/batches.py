"""Batch-level cold-chain review, without automatic safety clearance."""
from foodlife.exposure import assess_temperature_history

def review_batches(batches, reference_c, q10, allowed_max_c):
    results=[]
    seen=set()
    for batch in batches:
        ident=batch["batch_id"]
        if not isinstance(ident,str) or not ident.strip() or ident in seen:
            raise ValueError("unique nonempty batch IDs required")
        seen.add(ident)
        try:
            result=assess_temperature_history(batch["observations"],reference_c,q10,allowed_max_c)
            status="review_required" if result["requires_human_review"] else "no_threshold_excursion_detected"
        except (ValueError,TypeError,KeyError,OverflowError) as exc:
            result={"error":str(exc)}
            status="insufficient_or_invalid_data"
        results.append({"batch_id":ident,"status":status,"analysis":result})
    return results
