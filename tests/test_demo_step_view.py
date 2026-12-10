import unittest
import numpy as np
from demo.demo_step_view import output_for, changed_pixels


class StepViewTests(unittest.TestCase):
    def test_reindexing_alone_is_not_color_change(self):
        a=dict(labels=np.array([0,1]),centers=np.array([[10,20,30],[90,80,70]]))
        b=dict(labels=np.array([1,0]),centers=a['centers'][::-1])
        before=output_for(a,(1,2),'rgb')
        after=output_for(b,(1,2),'rgb')
        self.assertFalse(changed_pixels(before,after).any())

    def test_center_update_changes_color_without_labels(self):
        a=dict(labels=np.array([0,0]),centers=np.array([[10,20,30]]))
        b=dict(labels=a['labels'],centers=np.array([[11,20,30]]))
        self.assertTrue(changed_pixels(output_for(a,(1,2),'rgb'),output_for(b,(1,2),'rgb')).all())

    def test_structural_stage_does_not_invent_labels(self):
        self.assertIsNone(output_for(dict(labels=None,centers=np.ones((2,3))),(1,2),'rgb'))
