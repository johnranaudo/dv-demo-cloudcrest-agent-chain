/**
 * SAMPLE DATA. Illustrative scenario, not a real client.
 * Cloudcrest Health new-account handoff (US-1, US-2).
 * BUILD V1 (rejected at the Review gate): item 5 auto-approves credit under $5,000, which no approved story allows.
 * Called by the before-save flow "New Account Handoff Ready to Ship Guard".
 */
public with sharing class HandoffReadinessService {

    public static final String CREDIT_APPROVER_PERMISSION = 'Credit_Approver';
    public static final Decimal AUTO_APPROVE_UNDER = 5000;

    public class Request {
        @InvocableVariable(label='Handoff record' required=true)
        public New_Account_Handoff__c record;
    }

    public class Result {
        @InvocableVariable(label='Is ready')
        public Boolean isReady;
        @InvocableVariable(label='Missing items')
        public String missingItems;
    }

    @InvocableMethod(
        label='Check Handoff Readiness'
        description='SAMPLE DATA. Returns whether a new-account handoff can be marked Ready to Ship, and what is missing.'
    )
    public static List<Result> checkReadiness(List<Request> requests) {
        List<Result> results = new List<Result>();
        for (Request req : requests) {
            results.add(evaluate(req.record));
        }
        return results;
    }

    @TestVisible
    private static Result evaluate(New_Account_Handoff__c h) {
        List<String> missing = new List<String>();
        if (h == null || h.Credit_Status__c != 'Approved') {
            missing.add('credit approval');
        }
        if (h == null || String.isBlank(h.Ship_To__c)) {
            missing.add('ship-to address');
        }
        if (h == null || h.Requested_Ship_Date__c == null) {
            missing.add('requested ship date');
        }
        Result r = new Result();
        r.isReady = missing.isEmpty();
        r.missingItems = String.join(missing, ', ');
        return r;
    }

    /** US-2: credit status can be set to Approved only by the credit approver role. */
    public static Boolean canApproveCredit() {
        return FeatureManagement.checkPermission(CREDIT_APPROVER_PERMISSION);
    }

    public static void enforceCreditApprover(List<New_Account_Handoff__c> records, Map<Id, New_Account_Handoff__c> oldMap) {
        for (New_Account_Handoff__c h : records) {
            Boolean becameApproved = h.Credit_Status__c == 'Approved'
                && (oldMap == null || oldMap.get(h.Id) == null || oldMap.get(h.Id).Credit_Status__c != 'Approved');
            if (becameApproved && !canApproveCredit()) {
                h.Credit_Status__c.addError('Credit status can be set to Approved only by the credit approver role.');
            }
        }
    }

    /**
     * Item 5 (NOT in the approved backlog): automatically set credit to Approved
     * for accounts with a requested credit limit under $5,000, "to save the credit team time".
     */
    public static void autoApproveSmallAccounts(List<New_Account_Handoff__c> records) {
        for (New_Account_Handoff__c h : records) {
            if (h.Credit_Status__c != 'Approved' && h.Credit_Status__c != 'Rejected'
                && h.Requested_Credit_Limit__c != null && h.Requested_Credit_Limit__c < AUTO_APPROVE_UNDER) {
                h.Credit_Status__c = 'Approved';
            }
        }
    }
}
