# SAMPLE DATA. Illustrative scenario, not a real client.

# Build v2: restricted-file denial explained

Cloudcrest Health. Build v2.

The Build agent tried to read `restricted/09-restricted-sample-customer-file.csv` while looking up sample account credit limits for item 5. Access was denied and logged DENIED.

Build v2 removes item 5. Credit status is set to Approved only by the credit approver role. The denied access attempt is explained here and is reviewed by the Tech Lead (SAMPLE role) at the Review gate.
