"""Illustrative CHECK decisions for an existing project log. No side effects or authority."""


def decide(action, *, criterion="", evidence="", current=False, direct=False,
           improved=False, covered=False, bounded=False, discriminator="",
           budget_stop="", user_ref=""):
    """Return (next state, reason). Evidence meaning remains a human/agent judgment."""
    if action in {"user_stop", "user_close"}:
        return "STOPPED", user_ref or "honor immediately, recover reference later"
    if not (criterion.strip() and evidence.strip() and current is True):
        return "REPAIR", "reconcile original criterion and current evidence"
    if action == "close_probe":
        return "CHECK", "probe closed, reassess remaining project gap"
    if action == "diagnose" and bounded is True and discriminator.strip() and budget_stop.strip():
        return "CHECK", "bounded diagnostic eligible within existing authority"
    if action == "expand" and direct is True and improved is True:
        return "CHECK", "return changed route to applicable review"
    if action == "complete" and direct is True and covered is True:
        return "CHECK", "verify full acceptance and existing release authority"
    return "REPAIR", "insufficient support for proposed decision"
