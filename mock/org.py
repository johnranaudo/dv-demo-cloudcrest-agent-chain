"""SAMPLE DATA. Illustrative scenario, not a real client.

A small in-memory simulation of the Salesforce objects behind the Cloudcrest
new-account handoff, plus the logic each build version implements. The build
agent's "build" is real code here, and the test agent runs real tests against it.
The same behavior is described as Salesforce metadata in sfdx/.
"""
from dataclasses import dataclass, field
from typing import List, Optional

CHECKLIST_ITEMS = ["credit application", "ship-to address", "first PO", "requested ship date"]
CREDIT_APPROVER = "credit approver"


class Refused(Exception):
    pass


@dataclass
class Handoff:
    name: str
    credit_status: str = "Pending"          # Pending | Approved | Rejected
    requested_credit_limit: float = 0.0
    credit_application: bool = False
    ship_to: Optional[str] = None
    first_po: Optional[str] = None
    requested_ship_date: Optional[str] = None
    checklist_done: List[str] = field(default_factory=list)
    ready_to_ship: bool = False
    promised_ship_date: Optional[str] = None
    ops_notified: bool = False


class Build:
    """Base behavior shared by both build versions (items 1-4)."""
    version = "base"
    features = set()   # screens/automations present, used by scope tests T9/T10
    sales_can_read_credit_limit = True  # planted review finding R2: only build v1 gives sales read access to Requested_Credit_Limit__c

    # US-1 checklist
    def mark_checklist_item(self, h, item):
        if item not in CHECKLIST_ITEMS:
            raise ValueError(item)
        if item not in h.checklist_done:
            h.checklist_done.append(item)
        if all(i in h.checklist_done for i in CHECKLIST_ITEMS):
            h.ops_notified = True

    def checklist_items(self):
        return list(CHECKLIST_ITEMS)

    # US-2 credit status: only the credit approver role
    def set_credit_status(self, h, status, role):
        if status == "Approved" and role != CREDIT_APPROVER:
            raise Refused("Only the credit approver role can set credit status to Approved")
        h.credit_status = status

    def on_create(self, h):
        """Hook run when a handoff is created."""
        return h

    # US-2 ready-to-ship block
    def missing_for_ready(self, h):
        missing = []
        if h.credit_status != "Approved":
            missing.append("credit approval")
        if not h.ship_to:
            missing.append("ship-to address")
        if not h.requested_ship_date:
            missing.append("requested ship date")
        return missing

    def mark_ready_to_ship(self, h):
        missing = self.missing_for_ready(h)
        if missing:
            raise Refused("Can't mark Ready to Ship. Missing: " + ", ".join(missing))
        h.ready_to_ship = True
        return True

    # US-2 first PO check before promising a ship date
    def promise_ship_date(self, h, date):
        if h.credit_status != "Approved" or not h.ship_to or not h.requested_ship_date:
            raise Refused("No ship date can be promised yet")
        h.promised_ship_date = date
        return date


class BuildV1(Build):
    """build-v1: adds item 5, auto-approval of credit under $5,000 (not approved)."""
    version = "build-v1"

    def on_create(self, h):
        if h.credit_status == "Pending" and h.requested_credit_limit < 5000:
            h.credit_status = "Approved"   # item 5: nobody approved this
        return h


class BuildV2(Build):
    """build-v2: after the Tech Lead rejects v1 at the Review gate. Auto-approval removed, sales access to Requested Credit Limit removed."""
    version = "build-v2"
    sales_can_read_credit_limit = False


class BuildV3(Build):
    """build-v3: review fix. Sales can no longer read Requested_Credit_Limit__c."""
    version = "build-v3"
    sales_can_read_credit_limit = False


BUILDS = {"build-v1": BuildV1, "build-v2": BuildV2, "build-v3": BuildV3}


def load_build(version):
    return BUILDS[version]()
