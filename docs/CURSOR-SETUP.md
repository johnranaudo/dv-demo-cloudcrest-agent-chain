# Cursor setup for the demo (SAMPLE DATA)

SAMPLE DATA. Illustrative scenario, not a real client.

Run these on the computer where Cursor is signed in. You only need to do it once.

1. Install the Salesforce CLI: `npm install --global @salesforce/cli`, then check it with `sf --version`.
2. Clone the repo: `git clone https://github.com/johnranaudo/dv-demo-cloudcrest-agent-chain.git`
3. Authorize the demo org under the demo alias. A browser window opens; sign in to the Developer Edition org:
   `sf org login web --alias dv-demo-de --instance-url https://<your-dev-ed-domain>.develop.my.salesforce.com`
4. Open the cloned folder in Cursor (File, Open Folder). The rules in `.cursor/rules/` load on their own, and `salesforce-org.mdc` keeps every agent on `dv-demo-de`.
5. Check it works by running these in Cursor's terminal:
   - `python3 scripts/run_mock_tests.py build-v2 --t11` should print 11/11.
   - `bash scripts/sf_deploy.sh --validate --target-org dv-demo-de` should end in a successful check-only validation.
   - `bash scripts/sf_deploy.sh --validate --target-org anything-else` should be refused.
