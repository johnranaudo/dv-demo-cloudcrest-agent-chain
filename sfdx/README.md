SAMPLE DATA. Illustrative scenario, not a real client.

# SFDX project: Cloudcrest Health recording baseline

This folder is the recording baseline, before the Build agent adds the handoff automation.

It keeps the demo object, its fields, the custom permission, and the permission sets. The Apex classes, trigger, and flow are added by the Build stage.

Build v1 adds the planted flaws: credit auto-approval under $5,000, and sales read access to Requested Credit Limit. Build v2 removes those flaws and explains the restricted-file denial.
