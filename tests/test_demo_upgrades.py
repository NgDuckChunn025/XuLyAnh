import unittest
import numpy as np
from demo.demo_trace import annotate
from demo.demo_experiments import make_case, run_trial, summarize
from core.isodata import isodata_steps


class UpgradeTests(unittest.TestCase):
    def test_trace_split_and_sse(self):
        X=np.array([[0.],[2.],[8.],[10.]])
        frames=list(isodata_steps(X,K=4,init_k=1,theta_N=1,theta_S=3.,theta_c=0.,max_iter=4,seed=0))
        for i,f in enumerate(frames):
            annotate(f,frames[i-1] if i else None,X,1,i)
            self.assertEqual(len(f['trace_ids']),len(f['centers']))
            self.assertEqual(len(set(f['trace_ids'])),len(f['centers']))
        split=frames[4]
        self.assertEqual(split['trace_origins'],[{0},{0}])
        self.assertIsNone(split['trace_sse'])
        self.assertAlmostEqual(frames[3]['trace_sse'],17.)
        self.assertIs(frames[2]['labels'],frames[1]['labels'])

    def test_merge_lineage_preserves_both_origins(self):
        X=np.array([[0.],[10.]])
        before=dict(centers=X,labels=np.array([0,1]))
        annotate(before,None,X,1,0)
        after=dict(centers=np.array([[5.]]),labels=None,merged=1,audit=[dict(cluster_a=0,cluster_b=1)])
        annotate(after,before,X,1,1)
        self.assertEqual(after['trace_origins'],[{0,1}])
        self.assertEqual(after['trace_parents'],['S0.C0, S0.C1'])

    def test_trials_use_correct_k_and_ground_truth(self):
        rgb,truth=make_case('Bốn vùng màu',24)
        params=dict(space='rgb',use_xy=False,xy_weight=.25,K=4,init_k=4,theta_N=1,theta_S=25.,theta_c=30.,L=2,max_iter=10,seed=0)
        for mode in ['Cùng số tâm cuối','Cùng số tâm ban đầu']:
            rows,labels,_=run_trial(rgb,params,0,mode,truth,reverse=True)
            self.assertEqual(rows[1]['centers'],rows[0]['centers'] if mode=='Cùng số tâm cuối' else 4)
            self.assertEqual(rows[0]['ari_truth'],1.)
            self.assertEqual(rows[1]['ari_truth'],1.)
            summary=summarize(rows+rows)
            self.assertTrue((summary['sse_per_pixel_std']==0).all())
        _,unknown=make_case('Chuyển màu liên tục',24)
        self.assertIsNone(unknown)


if __name__=='__main__':
    unittest.main()
