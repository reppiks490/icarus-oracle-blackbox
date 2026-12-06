import unittest
from x37 import signal, measures, nln
class TestX37(unittest.TestCase):
 def test_peer_only_low(self): self.assertEqual(signal((101,99),(201,199),(100,99),(200,198)),1)
 def test_peer_only_high(self): self.assertEqual(signal((101,99),(201,199),(101,100),(202,200)),-1)
 def test_both_sweeps(self): self.assertEqual(signal((101,99),(201,199),(101,99),(202,198)),0)
 def test_neither(self): self.assertEqual(signal((101,99),(201,199),(101,99),(201,199)),0)
 def test_same_side_breach(self): self.assertEqual(signal((101,99),(201,199),(101,98),(201,198)),0)
 def test_signed_path(self): self.assertEqual(measures(1,[100,97,103,102]),(2,3,3))
 def test_short_path(self): self.assertEqual(measures(-1,[100,104,95,99]),(1,4,5))
 def test_empty_path(self):
  with self.assertRaises(ValueError): measures(1,[])
 def test_cycle(self): self.assertEqual(nln(56700),(3,3,3))
 def test_off_grid(self):
  with self.assertRaises(ValueError): nln(55800)
if __name__=='__main__':unittest.main()
