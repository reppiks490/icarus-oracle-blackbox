import unittest
from fractions import Fraction as F
from itertools import product
from contrast import ratio_range, contrast_range, nominal_contrast, independent_range
class TestContrast(unittest.TestCase):
    def test_ratio_sign(self):
        self.assertEqual(ratio_range(-2,1,10,1),(F(-1,3),F(-1,11)))
        self.assertEqual(ratio_range(2,1,10,1),(F(1,11),F(1,3)))
    def test_exact_corners(self):
        a=(100,200); rows=[(101,199),(102,201)]
        r=F(1,4); obs=[]
        for z in product((-1,1),repeat=6):
            p=[F(x)+r*y for x,y in zip([*a,*rows[0],*rows[1]],z)]
            obs.append(nominal_contrast(tuple(p[:2]),[tuple(p[2:4]),tuple(p[4:6])]))
        self.assertEqual(contrast_range(a,rows,r),(min(obs),max(obs)))
    def test_scale(self):
        a=(100,200); rows=[(101,199),(102,201)]
        self.assertEqual(contrast_range(a,rows,F(1,4)),contrast_range((200,400),[(202,398),(204,402)],F(1,2)))
    def test_subset(self):
        a=(100,200); rows=[(101,199),(102,201),(103,202)]
        x=contrast_range(a,rows,F(1,4));y=independent_range(a,rows,F(1,4))
        self.assertTrue(y[0]<=x[0]<=x[1]<=y[1]);self.assertLess(x[1]-x[0],y[1]-y[0])
    def test_constant(self):
        self.assertEqual(contrast_range((100,200),[(101,202)]*3,0),(0,0))
    def test_invalid(self):
        with self.assertRaises(ValueError):contrast_range((100,200),[],F(1,4))
        with self.assertRaises(ValueError):contrast_range((F(1,4),200),[(101,202)],F(1,4))
if __name__=='__main__':unittest.main()
