import unittest
import numpy as np
from PIL import Image
from src.overhaul.editorial.grading import composite, field_linear, grade, gradient


class GradingTests(unittest.TestCase):
    def test_multistop_linear_interpolation(self):
        spec={"kind":"linear","start":[0,0],"end":[1,0],
              "stops":[[0,"#000000"],[.5,"#808080"],[1,"#ffffff"]]}
        pixels=gradient(spec,(5,3))
        np.testing.assert_allclose(pixels[1,0],0)
        np.testing.assert_allclose(pixels[1,-1],1)
        self.assertGreater(float(pixels[1,2,0]),.21)
        self.assertLess(float(pixels[1,2,0]),.22)

    def test_light_moves_and_rim_composites(self):
        spec={"base":{"stops":[[0,"#101010"],[1,"#101010"]]},
              "lights":[{"center":[.2,.5],"travel":[.6,0],"radius":[.25,.3],
                         "opacity":.6,"color":"#aaaaaa"}]}
        a=field_linear(spec,(21,21),0)
        b=field_linear(spec,(21,21),1)
        self.assertGreater(a[10,4,0],b[10,4,0])
        self.assertLess(a[10,16,0],b[10,16,0])
        im=Image.new("RGB",(25,25),"black")
        composite(im,Image.new("RGBA",(5,5),(255,255,255,128)),(8,8))
        self.assertTrue(185<=im.getpixel((10,10))[0]<=189)

    def test_grade_is_deterministic_and_rolls_highlights(self):
        im=Image.new("RGB",(30,25),"#f8f8f8")
        a=grade(im,{"rolloff":.35})
        b=grade(im,{"rolloff":.35})
        self.assertEqual(a.tobytes(),b.tobytes())
        self.assertLess(np.max(a),248)


if __name__=="__main__":
    unittest.main()
