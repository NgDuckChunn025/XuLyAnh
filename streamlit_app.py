r"""Chạy: .\venv\Scripts\python.exe -m streamlit run streamlit_app.py"""
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st

from demo.demo_backend import decode_image, segment_image, png_bytes, boundary_overlay
from demo.demo_study import STUDIES, study_image, study_rows, study_archive
from demo.demo_learning import render_simulation, render_comparison
from demo.demo_explanations import parameter_guide
from demo.demo_display import display_image, detail_view, load_lesson

st.set_page_config(page_title='ISODATA Studio · Phân cụm ảnh', page_icon=':material/grain:',
                   layout='wide', initial_sidebar_state='expanded')
ROOT = Path(__file__).resolve().parent
SAMPLES = {'Phong cảnh': 'phongcanh.jpg', 'Vệ tinh': 'vetinh.jpg', 'Chân dung': 'chandung.jpg',
           'Logo': 'logo.jpg', 'X-quang': 'xquang.jpg',
           'Cà phê · màu và kết cấu': 'demo/coffee.png',
           'Mèo Chelsea · màu gần nhau': 'demo/chelsea.png',
           'Đồng xu · ảnh xám': 'demo/coins.png',
           'Bốn vùng màu · kiểm chứng': 'demo/four_regions.png',
           'Dải xám + ô nhỏ · kiểm chứng': 'demo/gray_regions.png'}
st.session_state.setdefault('result', None)
st.session_state.setdefault('result_key', None)
st.session_state.setdefault('visited', False)
st.session_state.setdefault('study_result', None)
st.session_state.setdefault('study_key', None)
# Migrate open sessions from the former 200-pixel teaching default once.
if st.session_state.get('input_quality_version') != 2:
    st.session_state['size'] = 640
    st.session_state['image_display'] = 'Vừa khung'
    st.session_state['input_quality_version'] = 2


@st.cache_data(max_entries=8, show_spinner=False)
def prepare_image(data, size):
    return decode_image(data, size)


@st.cache_data(max_entries=8, show_spinner=False)
def compute(data, size, parameters):
    rgb, original_size = prepare_image(data, size)
    result = segment_image(rgb, **parameters)
    result['original_size'] = original_size
    result['schema_version'] = 5
    return result


@st.cache_data(max_entries=4, show_spinner=False)
def compute_study(data, size, parameters, study_name):
    rgb, _ = prepare_image(data, size)
    return study_image(rgb, parameters, study_name)


def initial(key, value):
    """Avoid setting both a widget default and a lesson-provided state value."""
    return None if key in st.session_state else value


with st.sidebar:
    st.markdown('## :material/grain: ISODATA Studio')
    st.caption('PHÒNG THỰC NGHIỆM THỊ GIÁC MÁY TÍNH')
    st.subheader('01 · Chọn ảnh', anchor=False)
    source = st.segmented_control('Nguồn ảnh', ['Ảnh mẫu', 'Tải ảnh lên'], default=initial('source','Ảnh mẫu'),
                                  required=True, key='source', label_visibility='collapsed')
    data = None
    name = ''
    if source == 'Ảnh mẫu':
        sample = st.selectbox('Bộ ảnh thử nghiệm', list(SAMPLES), index=initial('sample',0), required=True, key='sample')
        path = ROOT/'images'/SAMPLES[sample]
        if path.exists():
            data = path.read_bytes()
            name = path.name
        else:
            st.error('Không tìm thấy ảnh mẫu. Hãy chọn ảnh khác hoặc tải ảnh lên.')
    else:
        upload = st.file_uploader('Chọn hoặc kéo thả ảnh', type=['jpg', 'jpeg', 'png', 'webp'],
                                  max_upload_size=12, key='upload')
        st.caption('PNG, JPG, WEBP · tối đa 12 MB')
        if upload is not None:
            data = upload.getvalue()
            name = upload.name
    st.subheader('02 · Thiết lập', anchor=False)
    space = st.segmented_control('Không gian màu', ['lab', 'rgb', 'gray'], default=initial('space','lab'),
                                 format_func=lambda x: {'lab':'Lab', 'rgb':'RGB', 'gray':'Xám'}[x],
                                 required=True, key='space')
    K = st.slider('Số cụm định hướng K', 2, 15, initial('target_k',5), key='target_k',
                   help='K định hướng thao tác tách/gộp; số cụm cuối có thể khác K.')
    linked_init = st.toggle('Khởi tạo bằng K', value=initial('linked_init',True), key='linked_init',
                            help='Bật: thay K cũng đổi số tâm ban đầu. Tắt: giữ riêng init_k để khảo sát tác động của chỉ K.')
    if linked_init:
        init_k = K
        st.caption(f'Số tâm ban đầu = {init_k}. K cuối vẫn do tách/gộp quyết định.')
    else:
        init_k = st.number_input('Số tâm ban đầu (giữ riêng)', 1, 25, 'min' if 'init_k' in st.session_state else 10, key='init_k')
        st.caption('Đổi K không đổi số tâm ban đầu. Kết quả có thể giống nhau — đây là hành vi hợp lệ.')
    with st.expander('Tham số nâng cao', icon=':material/tune:'):
        theta_s = st.slider('Ngưỡng tách θS', 5, 80, initial('theta_s',25), key='theta_s',
                             help='Ngưỡng thấp làm điều kiện tách dễ đạt hơn.')
        theta_c = st.slider('Ngưỡng gộp θc', 0, 100, initial('theta_c',30), key='theta_c',
                             help='Ngưỡng cao cho phép gộp các tâm cách xa nhau hơn.')
        min_percent = st.number_input('Cụm tối thiểu (% pixel)', .0, 5.0, 'min' if 'min_percent' in st.session_state else .2, .1, key='min_percent')
        st.caption('θN = max(1, phần nguyên của tỷ lệ × số pixel xử lý).')
        merge_pairs = st.number_input('Số cặp gộp tối đa mỗi vòng', 0, 10, 'min' if 'merge_pairs' in st.session_state else 2, key='merge_pairs')
        iterations = st.slider('Số vòng tối đa', 10, 100, initial('iterations',50), 10, key='iterations')
        use_xy = st.toggle('Thêm vị trí pixel XY', value=initial('use_xy',False), key='use_xy')
        xy_weight = st.slider('Trọng số vị trí', .0, 1.0, .25, .05, disabled=not use_xy, key='xy_weight')
        seed = st.number_input('Seed khởi tạo', 0, 9999, 'min' if 'seed' in st.session_state else 0, key='seed')
    st.subheader('03 · Độ phân giải đầu vào', anchor=False)
    size = st.select_slider('Cạnh xử lý tối đa (pixel)', [120, 160, 200, 240, 320, 400, 640, 800],
                            value=initial('size',640), key='size')
    st.caption('640 px: mặc định để giữ chi tiết khi phân cụm thật. 200 px: bài mô phỏng nhanh. 800 px: nhiều chi tiết hơn, chạy lâu hơn. Ảnh nhỏ không được phóng giả lên.')
    compare = st.toggle('So sánh K-means cùng số cụm', value=True, key='compare')
    with st.expander('Chất lượng hiển thị', icon=':material/image:'):
        st.selectbox('Cách xem ảnh', ['Giữ rõ pixel', 'Vừa khung', 'Kích thước thật'], index=initial('image_display',1), key='image_display',
                     help='Giữ rõ pixel phóng theo nearest-neighbor, không nội suy thêm màu. Đây là hiển thị, không thay đổi dữ liệu hay chỉ số.')
        st.caption('Độ phân giải đầu vào ở phía trên quyết định số pixel thực sự được đưa vào thuật toán. Các tùy chọn ở đây chỉ đổi cách hiển thị.')
    run = st.button('Phân cụm ảnh', type='primary', icon=':material/play_arrow:',
                     width='stretch', disabled=data is None, key='run')
    st.caption('Ảnh được xử lý trên máy chạy ứng dụng. Không tự ghi ảnh tải lên vào thư mục dự án.')

st.title('Phân cụm ảnh ISODATA')
with st.expander('Bài mẫu tách / gộp', icon=':material/school:'):
    st.caption('Các nút sau đặt lại ảnh và tham số sang bài minh họa đã kiểm chứng. Sau đó bấm Khởi tạo và Tiến một bước.')
    c1, c2 = st.columns(2)
    c1.button('Minh họa tách cụm', on_click=load_lesson, args=('split',), key='lesson_split', icon=':material/call_split:', width='stretch')
    c2.button('Minh họa gộp cụm', on_click=load_lesson, args=('merge',), key='lesson_merge', icon=':material/call_merge:', width='stretch')

if data is None:
    with st.container(border=True):
        st.subheader('Bắt đầu với một bức ảnh', anchor=False)
        st.markdown('Tải ảnh ở thanh bên trái, hoặc chuyển sang **Ảnh mẫu** để khám phá ngay.')
        st.caption('01 Chọn ảnh  →  02 Điều chỉnh tham số  →  03 Phân cụm & tải kết quả')
    st.stop()

try:
    rgb, original_size = prepare_image(data, size)
    source_preview, _ = prepare_image(data, 1200)
except ValueError as exc:
    st.error(str(exc), icon=':material/error:')
    st.stop()

params = dict(space=space, use_xy=use_xy, xy_weight=xy_weight, K=K, init_k=init_k,
              theta_N=max(1, int(len(rgb)*rgb.shape[1]*min_percent/100)), theta_S=float(theta_s),
              theta_c=float(theta_c), L=merge_pairs, max_iter=iterations, seed=seed, compare=compare)
signature = hashlib.sha256(data+json.dumps([6, size, min_percent, params], sort_keys=True).encode()).hexdigest()
st.caption(f'File nguồn {original_size[0]} × {original_size[1]} → đầu vào thuật toán {rgb.shape[1]} × {rgb.shape[0]} ({rgb.shape[0]*rgb.shape[1]:,} pixel). Không làm nét trước khi phân cụm.')
parameter_guide(params)
mode = st.segmented_control('Chế độ học và thực nghiệm',
                            ['Kết quả nhanh', 'Mô phỏng từng bước', 'Histogram & tập ảnh'],
                            default=initial('learning_mode','Kết quả nhanh'), required=True, key='learning_mode')
if mode == 'Mô phỏng từng bước':
    render_simulation(rgb, params, signature, source_preview)
    st.stop()
if mode == 'Histogram & tập ảnh':
    render_comparison(rgb, params, signature, ROOT, SAMPLES, size, min_percent)
    st.stop()
first_example = not st.session_state.visited and source == 'Ảnh mẫu'
st.session_state.visited = True
if run or first_example:
    with st.spinner('Đang tìm các vùng màu và điều chỉnh số cụm…'):
        try:
            st.session_state.result = compute(data, size, params)
            st.session_state.result_key = signature
        except ValueError as exc:
            st.session_state.result = None
            st.session_state.result_key = None
            st.error(str(exc))

result = st.session_state.result if st.session_state.result_key == signature else None
if result is None:
    st.info('Ảnh hoặc tham số đã thay đổi. Bấm “Phân cụm ảnh” để tạo kết quả tương ứng.', icon=':material/play_arrow:')
    st.image(source_preview, caption=f'{name} · xem từ file nguồn, chưa phải kết quả thuật toán', width='stretch', output_format='PNG', alt='Ảnh nguồn xem rõ trước khi phân cụm')
    st.stop()

with st.container(horizontal=True):
    st.badge('Đã hội tụ' if result['converged'] else 'Đã đạt giới hạn vòng lặp',
             color='green' if result['converged'] else 'orange')
    st.caption(f"{name}  ·  {rgb.shape[1]} × {rgb.shape[0]} pixel  ·  {str(space).upper()}"
               f"{' + XY' if use_xy else ''}  ·  seed {seed}")
st.markdown(f'**K định hướng: {K}**  →  **Tâm ban đầu: {init_k}**  →  **Cụm cuối: {result["k"]}**')

with st.container(horizontal=True):
    st.metric('Số cụm tìm được', str(result['k']), border=True)
    st.metric('Số vòng lặp', str(result['iterations']), border=True)
    st.metric('Thời gian ISODATA', f"{result['elapsed']:.2f} s", border=True,
               help='Thời gian thuật toán ở lần tính; không gồm đọc ảnh, vẽ và K-means. Kết quả lặp lại được dùng từ bộ nhớ đệm.')
    st.metric('SSE cuối ISODATA', f"{result['sse']:,.0f}", border=True,
               help='Tổng bình phương khoảng cách từ pixel đến tâm của nhãn cuối.')

view = st.segmented_control('Khám phá kết quả', ['So sánh ảnh', 'Khảo sát tham số', 'Quá trình phân cụm', 'Hiểu thuật toán'],
                            default='So sánh ảnh', required=True, key='view', label_visibility='collapsed')
if view == 'So sánh ảnh':
    output_method = st.segmented_control('Ảnh đầu ra', ['ISODATA', 'K-means'] if compare else ['ISODATA'],
                                         default='ISODATA', required=True, key='output_method')
    show_km = output_method == 'K-means' and result['km'] is not None
    output = result['km']['image'] if show_km else result['output']
    left, right = st.columns(2, gap='medium')
    with left, st.container(border=True):
        st.markdown('#### Ảnh nguồn · xem rõ chi tiết')
        st.image(source_preview, width='stretch', output_format='PNG', alt='Bản xem ảnh nguồn tối đa 1200 pixel, không lấy từ ảnh xử lý nhỏ')
        st.caption(f'File: {original_size[0]} × {original_size[1]} · bản xem: {source_preview.shape[1]} × {source_preview.shape[0]} · thuật toán chạy trên {rgb.shape[1]} × {rgb.shape[0]}')
        with st.expander('Xem đúng ảnh đưa vào thuật toán'):
            st.image(rgb, width='content', output_format='PNG', alt='Đúng các pixel đầu vào dùng tính nhãn và chỉ số')
    with right, st.container(border=True):
        st.markdown(f'#### {output_method} · {result["k"]} cụm')
        display_image(output, width='stretch', output_format='PNG', alt=f'Ảnh phân cụm bằng {output_method}')
        st.caption('Mỗi pixel nhận màu đại diện của cụm. Ảnh tải về có kích thước xử lý.')
    if show_km:
        st.caption(f"K-means: SSE {result['km']['sse']:,.0f} · {result['km']['elapsed']:.2f} s. "
                   'Cùng đặc trưng và số tâm; 1 khởi tạo, cùng giới hạn vòng, tiêu chí dừng khác nhau.')
    detail_view(data, result, params, signature, Path(name).stem, output_method)
    if st.toggle('Xem đường biên cụm ISODATA', key='show_boundaries'):
        display_image(boundary_overlay(rgb, result['labels']), width=560, output_format='PNG',
                 alt='Đường biên nhãn ISODATA màu hồng trên ảnh đầu vào')
        st.caption('Đường biên giữa nhãn cụm, không phải đường biên đối tượng đã được xác minh.')
    with st.container(horizontal=True):
        st.download_button('Tải ảnh kết quả', png_bytes(output),
                            file_name=f'{Path(name).stem}_{str(output_method).lower()}_{space}.png',
                            mime='image/png', icon=':material/download:', type='primary', on_click='ignore')
        report = dict(image=name, parameters=params, processing_size=[rgb.shape[1], rgb.shape[0]],
                      preprocessing='Pillow: EXIF transpose, alpha on white, Lanczos thumbnail',
                      max_size=size, tol=.1,
                      linked_initialization=linked_init,
                      clusters=result['k'], occupied_clusters=result['occupied'], sse=result['sse'],
                      iterations=result['iterations'], converged=result['converged'],
                      time_s=result['elapsed'], history=result['history'])
        st.download_button('Tải thông số ISODATA', json.dumps(report, ensure_ascii=False, indent=2),
                            file_name=f'{Path(name).stem}_isodata.json', mime='application/json',
                            icon=':material/description:', on_click='ignore')
    st.markdown('#### Bảng màu ISODATA')
    order = np.argsort(-result['counts'])
    strip = np.repeat(result['palette'][order][None, :, :], 18, axis=0)
    strip = np.repeat(strip, 40, axis=1)
    display_image(strip, width='stretch', output_format='PNG', alt='Các màu tâm cụm ISODATA, xếp theo số pixel giảm dần')
    st.caption('Các ô màu có chiều rộng bằng nhau; thứ tự từ cụm đông nhất đến ít nhất.')
elif view == 'Khảo sát tham số':
    st.subheader('Đổi một yếu tố, xem bốn kết quả', anchor=False)
    study_name = st.selectbox('Yếu tố cần khảo sát', list(STUDIES), key='study_name')
    st.caption('Giữ ảnh, kích thước, seed và các tham số còn lại theo cấu hình hiện tại. Mỗi ảnh dưới đây được tính thực, không làm khác màu để tạo hiệu ứng.')
    study_id = signature + study_name
    if st.button('Chạy 4 cấu hình', type='primary', icon=':material/science:', key='run_study'):
        with st.spinner('Đang chạy bốn cấu hình để so sánh…'):
            try:
                st.session_state.study_result = compute_study(data, size, params, study_name)
                st.session_state.study_key = study_id
            except ValueError as exc:
                st.error(str(exc))
    if study_name == 'K định hướng (giữ số tâm ban đầu)':
        st.info(f'Khảo sát này chỉ đổi K = 3, 5, 7, 9; giữ init_k = {init_k}. Để tái hiện demo cũ, tắt “Khởi tạo bằng K” và đặt số tâm ban đầu = 10, rồi bấm Phân cụm ảnh.')
    elif study_name == 'K và số tâm ban đầu cùng thay đổi':
        st.caption('K và init_k cùng nhận 2, 4, 8, 12. Đây là thay hai tham số cùng lúc, không phải tác động riêng của K.')
    elif study_name == 'K-means với K cố định':
        st.caption('Đây là K-means, không phải ép ISODATA trả đúng K. Nếu ảnh có ít màu khác nhau, một số tâm có thể không có pixel.')
    if st.session_state.study_key == study_id:
        runs = st.session_state.study_result
        for col, case in zip(st.columns(4), runs):
            with col, st.container(border=True):
                r, p = case['result'], case['parameters']
                st.markdown(f"#### Giá trị {case['value']:g}")
                display_image(r['output'], width='stretch', output_format='PNG', alt=f"Kết quả khảo sát giá trị {case['value']}")
                st.markdown(f"**{r['k']} tâm / {r['occupied']} cụm có pixel**")
                st.caption(f"K={p['K']} · init={p['init_k']} · {r['iterations']} vòng")
                if r['converged'] is not None:
                    st.badge('Hội tụ' if r['converged'] else 'Hết số vòng', color='green' if r['converged'] else 'orange')
        table = pd.DataFrame(study_rows(runs)).rename(columns={
            'value':'Giá trị', 'k_final':'Tâm cuối', 'occupied':'Cụm có pixel', 'iterations':'Vòng',
            'converged':'Hội tụ', 'rgb_mae':'MAE RGB', 'changed_pixels_pct':'Pixel khác (%)', 'ari':'ARI so với ảnh 1'})
        st.dataframe(table, hide_index=True, alt='Bảng so sánh bốn cấu hình và mức khác biệt với cấu hình đầu tiên')
        st.caption('MAE RGB = chênh lệch màu trung bình 0–255. ARI = 1 nghĩa phân hoạch giống nhau, bỏ qua tên nhãn; đây không phải accuracy vì không có nhãn chuẩn. Mọi độ khác biệt lấy ảnh số 1 làm mốc.')
        if all(c['difference']['rgb_mae'] == 0 for c in runs):
            st.success('Bốn ảnh đầu ra giống hệt nhau ở mức pixel. Đây là kết quả đo thực, không phải lỗi hiển thị.')
        else:
            st.caption('Số cụm bằng nhau chưa có nghĩa nhãn hoặc màu tâm giống nhau. SSE khác K/không gian đặc trưng không dùng để xếp hạng chất lượng.')
        st.download_button('Tải cả bộ khảo sát (.zip)', study_archive(runs, name, study_name, rgb,
                           dict(size=size, preprocessing='EXIF, alpha on white, Lanczos', tol=.1)),
                           file_name=f'{Path(name).stem}_study.zip', mime='application/zip',
                           icon=':material/download:', on_click='ignore')
    else:
        st.caption('Bấm “Chạy 4 cấu hình” để tạo ảnh và bảng so sánh. Kết quả của cấu hình cũ không được trộn vào lần mới.')
elif view == 'Quá trình phân cụm':
    h = result['history']
    trace = pd.DataFrame({'Vòng': range(1, result['iterations']+1), 'Số cụm': h['n_clusters'],
                          'SSE trong vòng': h['sse'], 'Dịch chuyển tâm': h['shift'], 'Thao tác': h['events']})
    left, right = st.columns(2)
    with left:
        st.subheader('Số cụm thay đổi thế nào?', anchor=False)
        st.line_chart(trace, x='Vòng', y='Số cụm', color='#16715B', height=260, alt='Số cụm theo từng vòng lặp')
    with right:
        st.subheader('Sai số trong quá trình', anchor=False)
        st.line_chart(trace, x='Vòng', y='SSE trong vòng', color='#B98436', height=260, alt='SSE theo từng vòng lặp')
    st.caption('Lịch sử ghi trước tách/gộp. SSE cuối được tính lại sau gán nhãn cuối; gộp cụm có thể làm SSE tăng.')
    st.dataframe(trace, hide_index=True, alt='Nhật ký thao tác và số liệu của mỗi vòng')
else:
    st.subheader('Một vòng lặp, ba quyết định', anchor=False)
    for title, body in [
        ('01 · Loại cụm nhỏ', f'Cụm có ít hơn {params["theta_N"]} pixel bị loại; pixel được gán lại, không bị xóa.'),
        ('02 · Tách cụm phân tán', f'Xét độ lệch chuẩn lớn nhất vượt θS = {theta_s}, cùng điều kiện số điểm và độ phân tán.'),
        ('03 · Gộp cụm gần nhau', f'Xét hai tâm cách nhau ít hơn θc = {theta_c}. Tâm mới là trung bình có trọng số số pixel.')]:
        with st.container(border=True):
            st.markdown(f'#### {title}')
            st.markdown(body)
    st.latex(r'\mu_j=\frac{1}{n_j}\sum_{x_i\in C_j}x_i\qquad\mathrm{SSE}=\sum_j\sum_{x_i\in C_j}\|x_i-\mu_j\|^2')
    st.caption('K là số cụm định hướng. Kết quả phân cụm màu chưa phải nhận diện đối tượng; số cụm ổn định chưa đủ chứng minh hội tụ.')
    with st.expander('Vì sao đổi K mà ảnh vẫn giống nhau?', expanded=True):
        st.markdown('K chỉ tham gia quy tắc chọn tách/gộp và điều kiện số cụm ít. Nếu init_k, seed và ngưỡng giữ nguyên, nhiều giá trị K có thể dẫn đến cùng quyết định. Khi bật **Khởi tạo bằng K**, cả K và số tâm ban đầu cùng đổi; kết quả vẫn không bắt buộc khác nhau.')
        st.markdown('Muốn nhìn tác động rõ hơn: thử **Ngưỡng gộp θc** trên ảnh cà phê, **Cụm tối thiểu** trên ảnh dải xám + ô nhỏ, hoặc dùng **K-means với K cố định** để đối chiếu.')

if source == 'Ảnh mẫu' and str(SAMPLES[sample]).startswith('demo/'):
    with st.expander('Nguồn ảnh và cách sử dụng trong báo cáo'):
        for entry in json.loads((ROOT/'images/demo/sources.json').read_text(encoding='utf-8')):
            if entry['file'] == name:
                st.markdown(f"**{entry['author']}** · {entry['license']}")
                st.markdown(entry['purpose'])
                if entry['url']:
                    st.link_button('Xem nguồn dữ liệu', entry['documentation'])

st.caption('ISODATA Studio · BTL Xử lý ảnh & Thị giác máy tính · NumPy implementation')
