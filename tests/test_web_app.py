"""Kiểm tra trạng thái UI bằng Streamlit AppTest, không mở trình duyệt."""
import unittest
from pathlib import Path
from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parents[1] / 'streamlit_app.py')


class WebAppTests(unittest.TestCase):
    def test_lesson_and_hd_display(self):
        app = AppTest.from_file(APP, default_timeout=60).run()
        original_sse = app.session_state['result']['sse']
        self.assertEqual(app.select_slider(key='size').value,640)
        self.assertEqual(max(app.session_state['result']['original'].shape[:2]),640)
        app.select_slider(key='detail_edge').set_value(600).run()
        app.button(key='detail_run').click().run()
        self.assertFalse(app.exception)
        images = app.session_state['detail_images']
        self.assertEqual(max(images[0].shape[:2]),600)
        self.assertEqual(images[0].shape,images[1].shape)
        app.toggle(key='detail_sharpen').set_value(True).run()
        self.assertFalse(app.exception)
        self.assertEqual(app.session_state['result']['sse'],original_sse)
        app.button(key='lesson_split').click().run()
        self.assertFalse(app.exception)
        self.assertEqual(app.slider(key='target_k').value,5)
        self.assertEqual(app.number_input(key='init_k').value,1)
        app.button(key='sim_reset').click().run()
        for _ in range(4):
            app.button(key='sim_next').click().run()
        self.assertFalse(app.exception)
        self.assertEqual(app.session_state['sim_frames'][-1]['split'],1)

    def test_step_simulator_and_histograms(self):
        app = AppTest.from_file(APP, default_timeout=40).run()
        app.segmented_control(key='learning_mode').set_value('Mô phỏng từng bước').run()
        app.button(key='sim_reset').click().run()
        self.assertEqual(app.session_state['sim_frames'][0]['stage'], 'Khởi tạo tâm')
        app.button(key='sim_next').click().run()
        self.assertFalse(app.exception)
        self.assertEqual(len(app.session_state['sim_frames']), 2)
        self.assertEqual(app.session_state['sim_frames'][1]['stage'], 'Gán cụm')
        app.button(key='sim_back').click().run()
        self.assertEqual(app.session_state['sim_index'], 0)
        app.slider(key='target_k').set_value(6).run()
        self.assertEqual(len(app.session_state['sim_frames']), 0)
        app.segmented_control(key='learning_mode').set_value('Histogram & tập ảnh').run()
        app.button(key='hist_run').click().run()
        self.assertFalse(app.exception)
        self.assertEqual(len(app.dataframe), 1)
        app.multiselect(key='batch_images').set_value(['Logo']).run()
        app.button(key='batch_run').click().run()
        self.assertFalse(app.exception)
        self.assertEqual(len(app.session_state['batch_result'][0]), 2)

    def test_study_and_uploaded_image(self):
        from pathlib import Path
        app = AppTest.from_file(APP, default_timeout=40).run()
        app.toggle(key='linked_init').set_value(False).run()
        app.number_input(key='init_k').set_value(10).run()
        app.button(key='run').click().run()
        app.segmented_control(key='view').set_value('Khảo sát tham số').run()
        app.button(key='run_study').click().run()
        self.assertFalse(app.exception)
        self.assertEqual(len(app.dataframe), 1)
        self.assertEqual(len(app.session_state['study_result']), 4)
        app.segmented_control(key='source').set_value('Tải ảnh lên').run()
        app.file_uploader(key='upload').upload('four_regions.png', Path('images/demo/four_regions.png').read_bytes()).run()
        app.button(key='run').click().run()
        self.assertFalse(app.exception)
        self.assertEqual(len(app.metric), 4)

    def test_new_parameters_require_run(self):
        app = AppTest.from_file(APP, default_timeout=40).run()
        self.assertFalse(app.exception)
        self.assertEqual(len(app.metric), 4)
        app.slider(key='target_k').set_value(6).run()
        self.assertFalse(app.exception)
        self.assertEqual(len(app.metric), 0)
        self.assertEqual(len(app.info), 1)
        app.button(key='run').click().run()
        self.assertFalse(app.exception)
        self.assertEqual(len(app.metric), 4)
        app.selectbox(key='sample').select('Logo').run()
        self.assertEqual(len(app.metric), 0)
        app.button(key='run').click().run()
        self.assertFalse(app.exception)
        self.assertEqual(len(app.metric), 4)


if __name__ == '__main__':
    unittest.main()
