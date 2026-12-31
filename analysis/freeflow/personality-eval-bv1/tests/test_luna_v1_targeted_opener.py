"""BV1-Luna v1 targeted repair, opener note: the targeted variant plus one fixed line."""
import json,unittest
import test_luna_v1_targeted as TT
T=TT.T
O=TT.load('t_luna_v1_targeted_opener','luna_v1_targeted_opener.py')

class Opener(TT.Process):
 """Process tests of the targeted variant, run against the opener variant."""
 def setUp(self):
  super().setUp();self.fresh=TT.T;self.api=T.BV.api_call;TT.T=O;self.obv=O._T.BV.api_call;O._T.BV.api_call=self.api
 def tearDown(self):
  O._T.BV.api_call=self.obv;TT.T=self.fresh;super().tearDown()

class OpenerRequest(unittest.TestCase):
 row={'condition':TT.FIX['VARY_13']['condition'],'text':TT.PUN}
 def test_differs_from_targeted_only_by_the_opener_note(self):
  a=T.payload(self.row);b=O.payload(self.row)
  self.assertEqual({k:v for k,v in a.items() if k!='messages'},{k:v for k,v in b.items() if k!='messages'})
  self.assertEqual(a['messages'][0],b['messages'][0])
  self.assertEqual(a['messages'][1]['content'].replace(T.REPAIR_NOTE,T.REPAIR_NOTE+O.OPENER_NOTE,1),b['messages'][1]['content'])
  self.assertNotEqual(a,b)
 def test_original_variant_is_untouched(self):
  self.assertEqual(T.ARM,'bv1-luna-v1-targeted-20261016');self.assertNotEqual(O.ARM,T.ARM)
  self.assertNotIn(O.OPENER_NOTE,T.REPAIR_NOTE)
 def test_note_quotes_no_sample(self):
  self.assertNotIn('storage facility',O.REPAIR_NOTE);self.assertNotIn('"But',O.OPENER_NOTE)
 def test_dropped_opener_still_fails_exact_check(self):
  s='It waits. But memory is not a store; it is a river.'
  self.assertEqual(O.quote_problem(TT.answer('Memory is not a store; it is a river.'),s),'quote_not_exact')
  self.assertEqual(O.quote_problem(TT.answer('But memory is not a store; it is a river.'),s),'')

if __name__=='__main__':unittest.main()
