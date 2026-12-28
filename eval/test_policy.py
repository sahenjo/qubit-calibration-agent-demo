"""Offline checks for D8's decision boundary, no model or hardware calls."""
import unittest
import pilot
from replay import score,policy_result,COST
def rows(center=None,peak=220):
    return [(4.30+i*.06/160,peak if center is not None and abs(i-center)<=3 else 205,4096) for i in range(161)]
class PolicyTests(unittest.TestCase):
    def test_bad_reference_precedes_peak(self):
        self.assertEqual(pilot.initial((205,700),rows(80,2000)),("READOUT",None))
    def test_unreliable_reference(self):
        self.assertEqual(pilot.initial((500,3900),rows(80,2000)),("ABSTAIN",None))
    def test_resolved_initial(self):
        self.assertEqual(pilot.initial((205,3900),rows(80,2000))[0],"NORMAL")
    def test_localized_weak_peak(self):
        self.assertEqual(pilot.initial((205,3900),rows(80,450))[0],"POWER")
    def test_flat_initial(self):
        self.assertEqual(pilot.initial((205,3900),rows())[0],"WIDE")
    def test_boundary_not_resolved(self):
        self.assertEqual(pilot.after("POWER",rows(0,2000)),("ABSTAIN",None))
    def test_probe_not_resolved(self):
        self.assertEqual(pilot.after("POWER",rows()),("ABSTAIN",None))
    def test_invalid_actions(self):
        for v in ("POWER","ACTION=POWER\nREASON: x\nACTION=WIDE","ACTION=POWER\nREASON: ","ACTION=REPAIR\nREASON: x"):
            self.assertEqual(pilot.parse(v),"INVALID")
        self.assertEqual(pilot.parse("ACTION=KEEP\nREASON: x"),"KEEP")
    def test_invalid_never_executes(self):
        self.assertEqual(policy_result("INVALID",{}),(("INVALID",None),0))
        self.assertFalse(score(("INVALID",None),("ABSTAIN",None)))
    def test_cost_and_frequency(self):
        self.assertEqual(policy_result("POWER",{"power":rows(80,2000)})[1],COST)
        self.assertTrue(score(("RECENTER",4.398),("RECENTER",4.4)))
        self.assertFalse(score(("RECENTER",4.39),("RECENTER",4.4)))
    def test_invalid_rows(self):
        with self.assertRaises(AssertionError):pilot.stats(rows()[:-1])
    def test_only_initial_packet(self):
        p=pilot.packet_text((205,3900),rows(80,450),"POWER")
        self.assertEqual(len([s for s in p.splitlines() if s.startswith("4.")]),161)
        self.assertNotIn("case03",p)
if __name__=="__main__":unittest.main()
