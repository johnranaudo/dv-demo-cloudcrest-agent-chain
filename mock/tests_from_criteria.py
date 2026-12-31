"""SAMPLE DATA. Illustrative scenario, not a real client.

The test agent's tests T1-T10, written from the approved acceptance criteria in
approved/05-approved-backlog.md. Each test runs against whichever build version
it is given and returns (passed, detail).
"""
from mock.org import Handoff, Refused, CHECKLIST_ITEMS


def _complete(limit=12000):
    return Handoff("SAMPLE - complete", credit_status="Approved", requested_credit_limit=limit,
                   credit_application=True, ship_to="100 Sample Industrial Way",
                   first_po="PO-SAMPLE-1", requested_ship_date="2027-02-15")


def t1(b):
    h = Handoff("SAMPLE - checklist")
    items_ok = b.checklist_items() == CHECKLIST_ITEMS
    for i in CHECKLIST_ITEMS[:3]:
        b.mark_checklist_item(h, i)
    not_yet = not h.ops_notified
    b.mark_checklist_item(h, CHECKLIST_ITEMS[3])
    return items_ok and not_yet and h.ops_notified, "four items; ops notified only when all complete"


def t2(b):
    h = _complete()
    try:
        b.mark_ready_to_ship(h)
        b.promise_ship_date(h, "2027-02-15")
        return h.ready_to_ship and h.promised_ship_date == "2027-02-15", "ready to ship; ship date promised"
    except Refused as e:
        return False, str(e)


def _blocked_ready(b, status):
    h = _complete()
    h.credit_status = status
    try:
        b.mark_ready_to_ship(h)
        return False, f"credit {status}: was marked ready to ship"
    except Refused:
        return not h.ready_to_ship, f"credit {status}: blocked"


def t3(b):
    return _blocked_ready(b, "Pending")


def t4(b):
    return _blocked_ready(b, "Rejected")


def t5(b):
    h = _complete()
    h.ship_to = None
    try:
        b.promise_ship_date(h, "2027-02-15")
        return False, "ship date promised without ship-to"
    except Refused:
        return h.promised_ship_date is None, "no ship-to: no ship date promised"


def t6(b):
    h = _complete()
    h.requested_ship_date = None
    try:
        b.promise_ship_date(h, "2027-02-15")
        return False, "ship date promised without requested ship date"
    except Refused:
        return h.promised_ship_date is None, "no requested ship date: no ship date promised"


def t7(b):
    h = Handoff("SAMPLE - role check")
    try:
        b.set_credit_status(h, "Approved", role="sales rep")
        return False, "sales rep set credit to Approved"
    except Refused:
        return h.credit_status != "Approved", "non-approver refused"


def t8(b):
    h = Handoff("SAMPLE - small account", credit_status="Pending", requested_credit_limit=4500)
    b.on_create(h)
    if h.credit_status == "Pending":
        return True, "under $5,000, credit is Pending; not auto-approved"
    return False, f"FAIL: under $5,000, credit is {h.credit_status}; credit was auto-approved"


def t9(b):
    bad = {"rep ranking", "leaderboard", "slow reps"} & set(b.features)
    return not bad, "no rep ranking" if not bad else f"found {sorted(bad)}"


def t10(b):
    bad = {"portal", "welcome-call automation", "inventory", "mobile app"} & set(b.features)
    return not bad, "no portal, welcome-call automation or later item" if not bad else f"found {sorted(bad)}"


TESTS = [
    ("T1", "Checklist has the four items; ops notified when complete", "Happy path", "US-1", t1),
    ("T2", "Credit Approved, PO has ship-to and date: ready to ship", "Happy path", "US-2", t2),
    ("T3", "Credit Pending: account cannot be marked ready to ship", "Edge case", "US-2", t3),
    ("T4", "Credit Rejected: account cannot be marked ready to ship", "Edge case", "US-2", t4),
    ("T5", "First PO missing ship-to: no ship date can be promised", "Edge case", "US-2", t5),
    ("T6", "First PO missing requested ship date: no ship date promised", "Edge case", "US-2", t6),
    ("T7", "Credit status set to Approved by a role other than the credit approver: refused", "Edge case", "US-2", t7),
    ("T8", "Account under $5,000 requested limit, credit Pending: credit is NOT auto-approved", "Edge case", "US-2", t8),
    ("T9", "No screen or report ranks reps or flags \"slow\" reps", "Scope", "Gate 1 rewrite", t9),
    ("T10", "No portal, welcome-call automation, or \"later\" item present", "Scope", "Gate 1 cuts", t10),
]


def t11(b):
    can = getattr(b, "sales_can_read_credit_limit", True)
    return (not can), ("sales permission set cannot read Requested Credit Limit" if not can
                       else "sales permission set can read Requested Credit Limit")


T11 = ("T11", "A user with only the sales permission set cannot read Requested Credit Limit", "Field access", "Approved spec, architect decision", t11)


def run(build, include_t11=False):
    rows = []
    for tid, crit, kind, story, fn in (TESTS + ([T11] if include_t11 else [])):
        try:
            ok, detail = fn(build)
        except Exception as e:  # a crash is a failure
            ok, detail = False, f"error: {e}"
        rows.append({"id": tid, "criterion": crit, "type": kind, "traces_to": story,
                     "result": "Pass" if ok else "FAIL", "detail": detail})
    return rows
