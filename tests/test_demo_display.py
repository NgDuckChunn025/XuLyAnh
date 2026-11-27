import unittest
import numpy as np
from demo.demo_display import crisp_pixels, predict_fixed_centers
from core.isodata import assign
from core.utils import image_to_features, features_to_image


class DisplayTests(unittest.TestCase):
    def test_crisp_view_preserves_pixels_colors_and_input(self):
        rgb=np.array([[[0,0,0],[255,25,10]],[[100,100,100],[0,0,0]]],dtype=np.uint8)
        before=rgb.copy()
        enlarged=crisp_pixels(rgb,4)
        self.assertEqual(enlarged.shape,(8,8,3))
        np.testing.assert_array_equal(enlarged[::4,::4],rgb)
        np.testing.assert_array_equal(rgb,before)
        self.assertEqual(len(np.unique(enlarged.reshape(-1,3),axis=0)),3)

    def test_hd_chunking_matches_direct_assignment_with_xy(self):
        rgb=np.random.default_rng(0).integers(0,256,(21,31,3),dtype=np.uint8)
        for space in ('rgb','lab','gray'):
            X=image_to_features(rgb,space,True,.4)
            centers=X[[1,50,600]].copy()
            labels,_=assign(X,centers)
            expected=features_to_image(labels,centers,rgb.shape[:2],space)
            actual=predict_fixed_centers(rgb,centers,space,True,.4,chunk_size=17)
            np.testing.assert_array_equal(actual,expected)


if __name__=='__main__':
    unittest.main()
