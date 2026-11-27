import unittest
import numpy as np
from core.isodata import isodata, isodata_steps
from demo.demo_learning import histogram_table


class LearningTests(unittest.TestCase):
    def test_center_mapping_tracks_structural_changes(self):
        from demo.demo_learning import center_mapping
        split = dict(split=1, audit=[dict(cluster=0,accepted=True),dict(cluster=1,accepted=False)])
        self.assertEqual([r['Tâm sau'] for r in center_mapping(split,None,1)], ['0, 1','2'])
        merge = dict(merged=1,before_centers=np.zeros((4,3)),audit=[dict(cluster_a=0,cluster_b=2)])
        rows = center_mapping(merge,None,1)
        self.assertEqual([r['Tâm trước'] for r in rows],['1','3','0 + 2'])
        self.assertEqual([r['Tâm sau'] for r in rows],['0','1','2'])
        previous = dict(labels=np.array([0,2,2]),centers=np.zeros((3,3)))
        rows = center_mapping(dict(removed=2),previous,10)
        self.assertEqual([r['Tâm sau'] for r in rows],['—','—','0'])

    def test_verdict_has_no_unproven_global_winner(self):
        from demo.demo_evaluation import evaluation_rows, recommendation
        rows=[dict(sse_per_pixel=10.,mae_rgb_original=4.,time_s=2.),
              dict(sse_per_pixel=12.,mae_rgb_original=3.,time_s=1.)]
        self.assertIn('ISODATA',recommendation(rows,'Giữ đặc trưng'))
        self.assertIn('K-means',recommendation(rows,'Giữ màu hiển thị'))
        self.assertIn('Chưa đủ',recommendation(rows,'Đúng đối tượng / ổn định'))
        self.assertEqual(len(evaluation_rows(rows)),7)
    def test_comparison_metrics_reference_original(self):
        from demo.demo_learning import comparison_rows
        original=np.zeros((2,2,3),dtype=np.uint8)
        result=dict(original=original, output=original+10, labels=np.zeros(4,dtype=int), k=1,
                    occupied=1,iterations=2,sse=8.,elapsed=.1,converged=True,
                    km=dict(image=original+20,labels=np.zeros(4,dtype=int),iterations=2,sse=12.,elapsed=.2))
        a,b=comparison_rows('fixture',result)
        self.assertEqual(a['sse_per_pixel'],2.)
        self.assertEqual(b['sse_per_pixel'],3.)
        self.assertEqual(a['mae_rgb_original'],10.)
        self.assertEqual(b['mae_rgb_original'],20.)

    def test_steps_are_real_and_match_final_run(self):
        X = np.array([[0.], [2.], [8.], [10.]])
        config = dict(K=4, init_k=1, theta_N=1, theta_S=3., theta_c=0., max_iter=10, seed=0)
        engine = isodata_steps(X, **config)
        first = next(engine)
        self.assertIsNone(first['labels'])
        frames = [first]
        while True:
            try:
                frames.append(next(engine))
            except StopIteration as end:
                stepped = end.value
                break
        assigned = frames[1]
        expected = ((X[:,None,:]-assigned['centers'][None,:,:])**2).sum(2).argmin(1)
        np.testing.assert_array_equal(assigned['labels'], expected)
        updated = frames[3]
        np.testing.assert_allclose(updated['centers'], [[5.]])
        split = frames[4]
        self.assertEqual(split['split'], 1)
        self.assertIsNone(split['labels'])
        self.assertTrue(split['audit'][0]['accepted'])
        np.testing.assert_allclose(sorted(split['centers'][:,0]), [5-.5*np.sqrt(17), 5+.5*np.sqrt(17)])
        fast = isodata(X, **config)
        np.testing.assert_array_equal(stepped[0], fast[0])
        np.testing.assert_allclose(stepped[1], fast[1])
        self.assertEqual(stepped[2]['events'], fast[2]['events'])
        np.testing.assert_allclose(first['centers'], frames[0]['centers'])

    def test_merge_audit_weighted_center(self):
        from core.isodata import merge_clusters
        audit = []
        centers, count = merge_clusters(np.array([[50.],[100.]]), np.array([100,20]), 60, 1, audit)
        self.assertEqual(count, 1)
        self.assertEqual(audit[0]['distance'], 50)
        np.testing.assert_allclose(centers, [[7000/120]])

    def test_histogram_counts_all_pixels_and_selection(self):
        values = np.array([0,7,8,255])
        full = histogram_table(values)
        selected = histogram_table(values, np.array([0,1,0,1]), 1)
        self.assertEqual(full['Số pixel'].sum(), 4)
        self.assertEqual(selected['Số pixel'].sum(), 2)
        self.assertEqual(full['Số pixel'].iloc[0], 2)
        self.assertEqual(full['Số pixel'].iloc[-1], 1)


if __name__=='__main__':
    unittest.main()
