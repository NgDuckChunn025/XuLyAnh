"""Display-only image controls and high-resolution prediction with fixed centers."""
import numpy as np
from PIL import Image, ImageFilter
import streamlit as st
from core.isodata import assign
from core.utils import image_to_features, features_to_image
from demo.demo_backend import decode_image, png_bytes


def crisp_pixels(rgb, factor=4):
    """Integer nearest-neighbor enlargement: adds no new colors or details."""
    return np.repeat(np.repeat(np.asarray(rgb), factor, axis=0), factor, axis=1)


def display_image(rgb, **kwargs):
    mode = st.session_state.get('image_display', 'Giữ rõ pixel')
    if mode == 'Giữ rõ pixel' and max(rgb.shape[:2]) <= 400:
        rgb = crisp_pixels(rgb, max(1, min(4, 1600//max(rgb.shape[:2]))))
    if mode == 'Kích thước thật':
        kwargs['width'] = min(rgb.shape[1], 1200)
    kwargs.setdefault('output_format', 'PNG')
    st.image(rgb, **kwargs)


def predict_fixed_centers(rgb, centers, space, use_xy, xy_weight, chunk_size=16384):
    if chunk_size < 1:
        raise ValueError('chunk_size phải dương')
    X = image_to_features(rgb, space, use_xy, xy_weight)
    labels = np.empty(len(X), dtype=np.int32)
    for start in range(0, len(X), chunk_size):
        labels[start:start+chunk_size], _ = assign(X[start:start+chunk_size], centers)
    return features_to_image(labels, centers, rgb.shape[:2], space)


@st.cache_data(max_entries=2, show_spinner=False)
def high_resolution(data, centers, space, use_xy, xy_weight, edge):
    original, _ = decode_image(data, edge)
    output = predict_fixed_centers(original, centers, space, use_xy, xy_weight)
    return original, output


def detail_view(data, result, params, signature, name, method):
    with st.expander('Xem rõ chi tiết · bản lớn và làm nét', icon=':material/zoom_in:'):
        st.caption('Bản lớn đọc thêm pixel từ file, rồi gán vào các tâm đã học. Không chạy lại tách/gộp ở độ phân giải lớn; số liệu chính vẫn thuộc ảnh xử lý. Không khôi phục được chi tiết vốn không có trong file.')
        edge = st.select_slider('Cạnh bản lớn (pixel)', [600, 900, 1200, 1600], value=1200, key='detail_edge')
        key = (signature, method, edge)
        if st.button('Tạo bản lớn', key='detail_run', type='primary'):
            centers = result['centers'] if method=='ISODATA' else result['km']['centers']
            with st.spinner('Đang gán pixel bản lớn theo tâm đã học…'):
                st.session_state.detail_images = high_resolution(data, centers, params['space'], params['use_xy'], params['xy_weight'], edge)
                st.session_state.detail_key = key
        if st.session_state.get('detail_key') != key:
            return
        original, output = st.session_state.detail_images
        for col, title, im in zip(st.columns(2), ['Đầu vào bản lớn', f'{method} · gán lại theo tâm'], [original, output]):
            with col, st.container(border=True):
                st.image(im, caption=f'{title} · {im.shape[1]} × {im.shape[0]}', width='stretch', output_format='PNG', alt=title)
        st.download_button('Tải kết quả bản lớn PNG', png_bytes(output), file_name=f'{name}_{method}_fixed_centers_hd.png', mime='image/png', key='detail_download')
        sharpen = st.toggle('Xem thêm bản làm nét nhẹ', key='detail_sharpen', help='Unsharp mask chỉ tăng tương phản biên để trình bày; không dùng ảnh này tính SSE, histogram hoặc so sánh thuật toán.')
        if sharpen:
            sharp = np.asarray(Image.fromarray(output).filter(ImageFilter.UnsharpMask(radius=1, percent=110, threshold=3)))
            st.image(sharp, width='stretch', output_format='PNG', alt='Bản hậu xử lý tăng nét nhẹ, không phải kết quả phân cụm nguyên bản')
            st.caption('BẢN TRÌNH BÀY · đã làm nét, có thể xuất hiện viền và màu mới. Bảng số liệu không thay đổi.')
            st.download_button('Tải bản trình bày đã làm nét', png_bytes(sharp), file_name=f'{name}_{method}_presentation_sharpened.png', mime='image/png', key='sharp_download')


def load_lesson(kind):
    settings = dict(source='Ảnh mẫu', sample='Bốn vùng màu · kiểm chứng', space='rgb',
                    linked_init=False, theta_s=10 if kind=='split' else 25,
                    theta_c=30 if kind=='split' else 60, init_k=1 if kind=='split' else 10,
                    target_k=5 if kind=='split' else 3, min_percent=.2, merge_pairs=2,
                    iterations=50, size=200, use_xy=False, seed=0, learning_mode='Mô phỏng từng bước')
    st.session_state.update(settings)
    st.session_state.pop('sim_key', None)
