/**
 * SAMPLE DATA. Illustrative scenario, not a real client.
 * Before insert/update on New Account Handoff.
 */
trigger NewAccountHandoffTrigger on New_Account_Handoff__c (before insert, before update) {
    HandoffReadinessService.enforceCreditApprover(Trigger.new, Trigger.oldMap);
    // Item 5 (not approved): runs after the role check, so small accounts are approved with no credit approver.
    HandoffReadinessService.autoApproveSmallAccounts(Trigger.new);
    // US-1: operations is notified when all four checklist items are complete.
    for (New_Account_Handoff__c h : Trigger.new) {
        h.Ops_Notified__c = h.Checklist_Credit_Application__c && h.Checklist_Ship_To__c
            && h.Checklist_First_PO__c && h.Checklist_Requested_Ship_Date__c;
    }
}
