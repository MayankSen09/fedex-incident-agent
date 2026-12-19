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
