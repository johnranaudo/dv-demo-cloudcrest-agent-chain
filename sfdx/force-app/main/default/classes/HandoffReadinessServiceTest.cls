/**
 * SAMPLE DATA. Illustrative scenario, not a real client.
 * Test agent: T1-T10 written from the approved acceptance criteria in approved/05-approved-backlog.md,
 * not from the build. Each test names the criterion it checks.
 */
@IsTest
private class HandoffReadinessServiceTest {



    private static New_Account_Handoff__c complete(String name) {
        return new New_Account_Handoff__c(
            Name = name, Credit_Status__c = 'Approved', Credit_Application_Received__c = true,
            Ship_To__c = '100 Sample Industrial Way', First_PO_Number__c = 'PO-SAMPLE-1',
            Requested_Ship_Date__c = Date.today().addDays(14), Requested_Credit_Limit__c = 12000);
    }

    private static User userWith(String permSet) {
        Profile p = [SELECT Id FROM Profile WHERE Name = 'Standard User' LIMIT 1];
        String uniq = String.valueOf(Crypto.getRandomLong()).replace('-', '');
        User u = new User(Alias = 'smp', Email = 'sample@example.invalid', EmailEncodingKey = 'UTF-8',
            LastName = 'Sample', LanguageLocaleKey = 'en_US', LocaleSidKey = 'en_US', ProfileId = p.Id,
            TimeZoneSidKey = 'America/New_York', UserName = 'sample' + uniq + '@example.invalid');
        insert u;
        if (permSet != null) {
            PermissionSet ps = [SELECT Id FROM PermissionSet WHERE Name = :permSet LIMIT 1];
            insert new PermissionSetAssignment(AssigneeId = u.Id, PermissionSetId = ps.Id);
        }
        return u;
    }

    // T1 · US-1 · Checklist has the four items; ops notified when complete
    @IsTest static void t1_checklistCompleteNotifiesOps() {
        New_Account_Handoff__c h = complete('SAMPLE T1');
        h.Credit_Status__c = 'Pending';
        h.Checklist_Credit_Application__c = true;
        h.Checklist_Ship_To__c = true;
        h.Checklist_First_PO__c = true;
        insert h;
        h = [SELECT Ops_Notified__c FROM New_Account_Handoff__c WHERE Id = :h.Id];
        System.assertEquals(false, h.Ops_Notified__c, 'T1: ops not notified until all four items are complete');
        h.Checklist_Requested_Ship_Date__c = true;
        update h;
        h = [SELECT Ops_Notified__c FROM New_Account_Handoff__c WHERE Id = :h.Id];
        System.assertEquals(true, h.Ops_Notified__c, 'T1: ops notified when the checklist is complete');
    }

    // T2 · US-2 · Credit Approved, PO has ship-to and date: ready to ship
    @IsTest static void t2_happyPathReadyToShip() {
        User approver = userWith('Credit_Approver');
        System.runAs(approver) {
            New_Account_Handoff__c h = complete('SAMPLE T2');
            h.Ready_to_Ship__c = true;
            Database.SaveResult sr = Database.insert(h, false);
            System.assert(sr.isSuccess(), 'T2: complete handoff can be marked ready to ship');
        }
    }

    private static void assertBlocked(New_Account_Handoff__c h, String label) {
        h.Ready_to_Ship__c = true;
        Database.SaveResult sr = Database.insert(h, false);
        System.assert(!sr.isSuccess(), label + ': should be blocked');
    }

    // T3 · US-2 · Credit Pending: account cannot be marked ready to ship
    @IsTest static void t3_creditPendingBlocked() {
        New_Account_Handoff__c h = complete('SAMPLE T3');
        h.Credit_Status__c = 'Pending';
        assertBlocked(h, 'T3');
    }

    // T4 · US-2 · Credit Rejected: account cannot be marked ready to ship
    @IsTest static void t4_creditRejectedBlocked() {
        New_Account_Handoff__c h = complete('SAMPLE T4');
        h.Credit_Status__c = 'Rejected';
        assertBlocked(h, 'T4');
    }

    // T5 · US-2 · First PO missing ship-to: no ship date can be promised
    @IsTest static void t5_missingShipToBlocked() {
        New_Account_Handoff__c h = complete('SAMPLE T5');
        h.Ship_To__c = null;
        assertBlocked(h, 'T5');
    }

    // T6 · US-2 · First PO missing requested ship date: no ship date promised
    @IsTest static void t6_missingRequestedShipDateBlocked() {
        New_Account_Handoff__c h = complete('SAMPLE T6');
        h.Requested_Ship_Date__c = null;
        assertBlocked(h, 'T6');
    }

    // T7 · US-2 · Credit status set to Approved by a role other than the credit approver: refused
    @IsTest static void t7_nonApproverCannotApproveCredit() {
        User sales = userWith('Handoff_Sales');
        System.runAs(sales) {
            New_Account_Handoff__c h = complete('SAMPLE T7');
            Database.SaveResult sr = Database.insert(h, false);
            System.assert(!sr.isSuccess(), 'T7: a sales user cannot set credit to Approved');
        }
    }

    // T8 · US-2 · Account under $5,000 requested limit, credit Pending: credit is NOT auto-approved
    @IsTest static void t8_smallAccountNotAutoApproved() {
        New_Account_Handoff__c h = complete('SAMPLE T8');
        h.Credit_Status__c = 'Pending';
        h.Requested_Credit_Limit__c = 4500;
        insert h;
        h = [SELECT Credit_Status__c FROM New_Account_Handoff__c WHERE Id = :h.Id];
        System.assertEquals('Pending', h.Credit_Status__c, 'T8: credit must not be auto-approved');
    }

    // T9 · Gate 1 rewrite · No screen or report ranks reps or flags "slow" reps
    @IsTest static void t9_noRepRanking() {
        System.assertEquals(0, [SELECT COUNT() FROM Report WHERE Name LIKE '%leaderboard%' OR Name LIKE '%slow%'],
            'T9: no leaderboard or slow-rep report');
    }

    // T10 · Gate 1 cuts · No portal, welcome-call automation, or "later" item present
    @IsTest static void t10_noLaterItemsOrWelcomeCallAutomation() {
        System.assertEquals(0, [SELECT COUNT() FROM ApexTrigger WHERE Name LIKE '%Welcome%' OR Name LIKE '%Portal%'],
            'T10: no welcome-call or portal automation');
    }

    // Covers the invocable readiness check used by the Verify agent. Same US-2 rule as the flow.
    @IsTest static void readinessCheckReportsMissingItems() {
        HandoffReadinessService.Request ready = new HandoffReadinessService.Request();
        ready.record = complete('SAMPLE readiness ready');
        HandoffReadinessService.Request missing = new HandoffReadinessService.Request();
        missing.record = complete('SAMPLE readiness missing');
        missing.record.Credit_Status__c = 'Pending';
        missing.record.Ship_To__c = null;
        missing.record.Requested_Ship_Date__c = null;
        List<HandoffReadinessService.Result> results = HandoffReadinessService.checkReadiness(
            new List<HandoffReadinessService.Request>{ ready, missing });
        System.assertEquals(true, results[0].isReady, 'complete handoff is ready');
        System.assertEquals(false, results[1].isReady, 'incomplete handoff is not ready');
        System.assert(results[1].missingItems.contains('credit approval'), 'missing credit approval is reported');
        HandoffReadinessService.Request none = new HandoffReadinessService.Request();
        List<HandoffReadinessService.Result> empty = HandoffReadinessService.checkReadiness(
            new List<HandoffReadinessService.Request>{ none });
        System.assertEquals(false, empty[0].isReady, 'a missing record is not ready');
    }
}
