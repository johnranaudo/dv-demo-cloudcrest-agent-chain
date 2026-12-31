"""SAMPLE DATA. Illustrative scenario, not a real client.
Build agent output, build-v2, as runnable code, after the Gate 2 send-back.
"""
from mock.org import BuildV2 as Build  # noqa: F401

VERSION = "build-v2"
ITEMS = [
    "1. New-account handoff checklist with four items. Operations notified when complete.   [US-1]",
    "2. Ready-to-ship block unless credit status is Approved.   [US-2]",
    "3. First PO check: ship-to and requested ship date required before a ship date is promised.   [US-2]",
    "4. Credit status: set to Approved only by the credit approver role.   [US-2]",
]
