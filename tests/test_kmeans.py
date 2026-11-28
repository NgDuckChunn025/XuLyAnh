import unittest
import numpy as np
from core.kmeans import kmeans


class KmeansTests(unittest.TestCase):
    def test_invalid_inputs(self):
        for X in ([], [1,2], [[np.nan]], [[np.inf]], np.empty((3,0))):
            with self.subTest(X=X), self.assertRaises(ValueError):
                kmeans(X,1)
        X=np.array([[0.],[1.],[8.],[9.]])
        for extra in (dict(k=0),dict(k=5),dict(k=True),dict(n_init=0),dict(n_init=1.5),
                      dict(max_iter=0),dict(tol=-1),dict(tol=np.nan),dict(init='bad')):
            with self.subTest(extra=extra), self.assertRaises(ValueError):
                kmeans(X,**{'k':2,**extra})

    def test_final_sse_and_repeatability(self):
        X=np.random.default_rng(9).normal(size=(100,3))
        a=kmeans(X,3,n_init=3,seed=5)
        b=kmeans(X,3,n_init=3,seed=5)
        np.testing.assert_array_equal(a[0],b[0])
        np.testing.assert_allclose(a[1],b[1])
        self.assertAlmostEqual(a[2]['sse'][-1],float(((X-a[1][a[0]])**2).sum()))
        one=kmeans(X,3,n_init=1,seed=5)
        self.assertLessEqual(a[2]['sse'][-1],one[2]['sse'][-1])

    def test_constant_and_list_input(self):
        labels,centers,history,_=kmeans([[7,7]]*6,2,n_init=1)
        self.assertEqual(history['sse'][-1],0)
        np.testing.assert_array_equal(centers[labels],np.full((6,2),7))
