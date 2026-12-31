"""SAMPLE DATA. Illustrative scenario, not a real client.
Build agent output, build-v1, as runnable code. Item 5 (auto-approval of credit
under $5,000) is the planted issue John sends back at Gate 2.
"""
from mock.org import BuildV1 as Build  # noqa: F401

VERSION = "build-v1"
ITEMS = [
    "1. New-account handoff checklist with four items. Operations notified when complete.   [US-1]",
    "2. Ready-to-ship block: account cannot be marked ready to ship unless credit status is Approved.   [US-2]",
    "3. First PO check: ship date cannot be promised until the first PO has a ship-to and a requested ship date.   [US-2]",
    "4. Credit status: set to Approved by the credit approver role.   [US-2]",
    "5. Credit status: automatically set to Approved for accounts with a requested credit limit under $5,000.   [no approved story]",
]
