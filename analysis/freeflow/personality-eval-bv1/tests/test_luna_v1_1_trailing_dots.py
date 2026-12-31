"""Trailing-dots exception: v1.1's request and checks, for one more source shape, refused for all others."""
import importlib.util,unittest
from pathlib import Path
H=Path(__file__).resolve().parents[1]
def load(n,f):
 s=importlib.util.spec_from_file_location(n,H/f);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
A=load('t_v11','luna_v1_1.py');D=load('t_dots','luna_v1_1_trailing_dots.py')
BODY='the morning opens its pale hand over the sleeping town\nand every quiet window waits for one spark to rise'
def answer(q):return '## Evidence line\n> '+q+'\n\n## Next\nx'

class Scope(unittest.TestCase):
 def test_qualifying(self):
  for s in (BODY+'...',BODY+'......',BODY+'...\n '):self.assertTrue(D.trailing_dots_only(s),s)
 def test_refused(self):
  for s in (BODY,BODY+'.',BODY+'..',BODY+'!...',BODY+'...?','one... '+BODY+'...','One. '+BODY+'......',BODY+'... and on',BODY+'. ...','......','  ...'):
   self.assertFalse(D.trailing_dots_only(s),s)
   for f in (lambda:D.payload({'condition':'VARY','text':s}),lambda:D.quote_problem(answer('x'),s)):
    with self.assertRaises(ValueError):f()

class SameAsV11(unittest.TestCase):
 def test_request_is_v11s_for_the_same_text(self):
  # v1.1's own request for the undotted body, with the dots put back, is ours exactly.
  a=A.payload({'condition':'VARY','text':BODY});b=D.payload({'condition':'VARY','text':BODY+'......'})
  a['messages'][1]['content']=a['messages'][1]['content'].replace(BODY,BODY+'......',1)
  self.assertEqual(a,b);self.assertIn(A.EXCERPT_RULE,b['messages'][1]['content'])
 def test_checks_are_v11s(self):
  s=BODY+'......'
  q=lambda t:D.quote_problem(answer(t),s)
  self.assertEqual(q('the morning opens its pale hand over the sleeping town'),'')
  self.assertEqual(q('the morning opens its pale hand over the sleepy town'),'quote_not_exact')
  self.assertEqual(q('the morning opens its pale'),'excerpt_length')
  self.assertEqual(q('morning opens its pale hand over the sleeping tow'),'excerpt_word_boundary')
 def test_original_untouched(self):
  self.assertEqual(A.ARM,'bv1-luna-v1.1-20261016');self.assertNotEqual(D.ARM,A.ARM)
  self.assertEqual(D._L.ARM,D.ARM);self.assertFalse(A.unpunctuated(BODY+'...'));self.assertTrue(A.unpunctuated(BODY))

if __name__=='__main__':unittest.main()
