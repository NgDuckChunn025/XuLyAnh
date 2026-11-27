import unittest
import numpy as np
from demo.demo_study import study_image, difference_metrics, study_archive
from demo.demo_backend import boundary_overlay
from io import BytesIO
import zipfile
import json


class StudyTests(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(2)
        self.rgb = rng.integers(0, 256, (16, 16, 3), dtype=np.uint8)
        self.p = dict(space='rgb', use_xy=False, xy_weight=.25, K=5, init_k=10,
                      theta_N=1, theta_S=25., theta_c=30., L=2, max_iter=10, seed=0, compare=False)

    def test_fixed_vs_linked_initialization(self):
        fixed = study_image(self.rgb, self.p, 'K định hướng (giữ số tâm ban đầu)')
        self.assertTrue(all(r['parameters']['init_k']==10 for r in fixed))
        linked = study_image(self.rgb, self.p, 'K và số tâm ban đầu cùng thay đổi')
        self.assertTrue(all(r['parameters']['init_k']==r['parameters']['K'] for r in linked))
        self.assertEqual(self.p['K'], 5)
        data = study_archive(fixed, 'test.png', 'K', self.rgb)
        with zipfile.ZipFile(BytesIO(data)) as z:
            self.assertEqual(len(json.loads(z.read('report.json'))['rows']), 4)
            self.assertIn('case_4.png', z.namelist())

    def test_label_permutation_not_a_difference(self):
        a=dict(output=self.rgb, labels=np.array([0, 0, 1, 1]))
        b=dict(output=self.rgb.copy(), labels=np.array([1, 1, 0, 0]))
        self.assertEqual(difference_metrics(a,b),dict(rgb_mae=0.,changed_pixels_pct=0.,ari=1.))

    def test_boundary_overlay_does_not_mutate_input(self):
        source=np.zeros((2,2,3),dtype=np.uint8)
        output=boundary_overlay(source,np.array([0,0,1,1]))
        self.assertTrue((source==0).all())
        self.assertTrue((output[1]==[255,30,120]).all())


if __name__ == '__main__':
    unittest.main()
