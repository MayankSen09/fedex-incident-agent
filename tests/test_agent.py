import sys,os,unittest
sys.path.insert(0,os.path.join(os.path.dirname(__file__),".."))
import agent,tools,simulator
class T(unittest.TestCase):
    def test_all_scenarios_correct(self):
        self.assertEqual(agent.score_all()["accuracy"],"4/4")
    def test_false_alarm(self):
        self.assertEqual(agent.diagnose("false_alarm")["verdict"],"false_alarm")
    def test_every_claim_cited(self):
        for s in simulator.list_scenarios():
            d=agent.diagnose(s); self.assertTrue(d["evidence_citations"]); self.assertTrue(d["ledger_verified"])
    def test_no_write_tool(self):
        with self.assertRaises(PermissionError): tools.call("restart_service","schema_drift")
        self.assertFalse(any("write" in t or "restart" in t for t in tools.READ_ONLY_TOOLS))
if __name__=="__main__": unittest.main()

class Level2(unittest.TestCase):
    def test_approval_package_complete(self):
        for s in simulator.list_scenarios():
            p=agent.diagnose(s)["approval_package"]; r=p["remediation_recommendation"]
            self.assertFalse(r["executed_by_agent"])
            for k in ("proposed_fix","risks","validation","rollback"): self.assertTrue(r[k],(s,k))
            self.assertEqual(p["decision_required"],["approve","reject","send_back"])
    def test_false_alarm_recommends_no_action(self):
        p=agent.diagnose("false_alarm")["approval_package"]
        self.assertIn("No remediation",p["remediation_recommendation"]["proposed_fix"])
    def test_unseen_incident_same_class(self):
        # Hidden-incident drill: new ids, new wording, same failure class.
        alert={"node":"warehouse","signal":"row_count_drop","severity":"high","onset":"09:10","detail":"rows down"}
        ev=[{"id":"x1","kind":"log","node":"transform","ts":"09:02","summary":"schema mismatch on orders: expected amount_inr, got amt; rows quarantined"},
            {"id":"x2","kind":"deploy","node":"source_api","ts":"09:00","summary":"Deploy v9 renamed amount_inr to amt"},
            {"id":"x3","kind":"metric","node":"warehouse","ts":"09:10","summary":"row_count 40% of baseline"}]
        deps={"node":"warehouse","upstream":["transform"],"graph":simulator.DEPENDENCIES}
        d=agent.diagnose_evidence(alert,ev,deps)
        self.assertEqual(d["failure_class"],"schema_drift"); self.assertGreaterEqual(d["confidence"],60)
        self.assertTrue(d["approval_package"]["remediation_recommendation"]["impact_blast_radius_downstream"])
    def test_weak_evidence_says_so(self):
        alert={"node":"dashboard","signal":"odd","severity":"low","onset":"09:10","detail":"?"}
        ev=[{"id":"y1","kind":"metric","node":"dashboard","ts":"09:10","summary":"one unexplained blip"}]
        deps={"node":"dashboard","upstream":["warehouse"],"graph":simulator.DEPENDENCIES}
        d=agent.diagnose_evidence(alert,ev,deps)
        self.assertIn("Inconclusive",d["root_cause"]); self.assertTrue(d["missing_evidence"])
        self.assertIn("too weak",d["approval_package"]["remediation_recommendation"]["proposed_fix"])
