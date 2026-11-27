"""Step-by-step teaching and histograms using the actual ISODATA engine."""
import numpy as np
import pandas as pd
import streamlit as st
from typing import Any
from core.isodata import isodata_steps
from core.utils import image_to_features, features_to_image
from demo.demo_backend import segment_image, decode_image
from demo.demo_explanations import comparison_guide, metric_guide
from demo.demo_display import display_image
from demo.demo_evaluation import evaluation_rows, recommendation
from demo.demo_trace import annotate, render_trace
from demo.demo_experiments import render_experiments


def histogram_table(values, labels=None, cluster=None):
    values = np.asarray(values).ravel()
    if labels is not None and cluster is not None:
        values = values[np.asarray(labels).ravel() == cluster]
    counts, edges = np.histogram(values, bins=np.arange(0, 257, 8))
    return pd.DataFrame({'Mức đầu bin': edges[:-1], 'Số pixel': counts})


def show_histograms(rgb, labels, space, prefix):
    names = {'rgb': ['R', 'G', 'B'], 'lab': ['L (8-bit)', 'a (8-bit)', 'b (8-bit)'], 'gray': ['Mức xám']}[space]
    features = image_to_features(rgb, space)
    st.markdown('#### Phân bố màu bên trong một cụm')
    controls = st.columns(2)
    axis = controls[0].selectbox('Kênh histogram', range(len(names)), format_func=lambda i: names[i], key=prefix+'_axis', help='Chọn một chiều màu để xem số pixel theo từng khoảng 8 mức.')
    counts = np.bincount(labels)
    cluster = controls[1].selectbox('Cụm cần phân tích', list(np.flatnonzero(counts)), key=prefix+'_cluster',
                           format_func=lambda j: f'Cụm {j} · {counts[j]} pixel')
    original = histogram_table(features[:, axis]).rename(columns={'Số pixel': 'Toàn ảnh'})
    selected = histogram_table(features[:, axis], labels, cluster)
    original['Cụm đã chọn'] = selected['Số pixel']
    members = features[np.asarray(labels)==cluster, axis]
    st.caption(f'Kênh đang xem: trung bình {members.mean():.2f} · độ lệch chuẩn {members.std():.2f} · {len(members):,} pixel. Độ rộng trên một kênh hỗ trợ giải thích phân tán; thuật toán xét toàn bộ đặc trưng và các điều kiện tách khác.')
    plot, preview = st.columns([2, 1], gap='large')
    with plot, st.container(border=True):
        st.markdown('**Histogram · phân bố giá trị pixel**')
        st.bar_chart(original, x='Mức đầu bin', y=['Toàn ảnh', 'Cụm đã chọn'], stack=False,
                 alt='Histogram cùng bin 8 mức của toàn ảnh và pixel gốc thuộc cụm đã chọn')
    mask = np.asarray(labels).reshape(rgb.shape[:2]) == cluster
    isolated = (rgb.astype(float)*.12).astype(np.uint8)
    isolated[mask] = rgb[mask]
    with preview, st.container(border=True):
        st.markdown(f'**Cụm {cluster} · {counts[cluster]/len(labels):.1%} ảnh**')
        display_image(isolated, width='stretch', alt='Vị trí pixel của cụm đã chọn trên ảnh gốc')
        st.caption('Vùng sáng giữ màu gốc của cụm; phần còn lại được làm tối để định vị.')
    st.caption('Histogram dùng giá trị pixel đầu vào, không phải màu tâm đã thay thế. Trục ngang: bin 8 mức, trục dọc: số pixel. Histogram một kênh chồng nhau không có nghĩa hai cụm giống nhau trong toàn bộ không gian đặc trưng.')
    st.markdown('**Quy mô cụm · số pixel theo nhãn**')
    st.bar_chart(pd.DataFrame({'Cụm': [str(i) for i in range(len(counts))], 'Số pixel': counts}),
                 x='Cụm', y='Số pixel', alt='Quy mô từng cụm, khác với histogram cường độ')


def center_mapping(current, previous, theta_N):
    """Explain the engine's actual reindexing, without matching by color."""
    rows = []
    def add(old, new, action):
        rows.append({'Tâm trước': str(old), 'Tâm sau': str(new), 'Thao tác': action})
    if current.get('split', 0):
        target = 0
        for item in current['audit']:
            if item['accepted']:
                add(item['cluster'], f'{target}, {target+1}', 'Tách thành hai tâm')
                target += 2
            else:
                add(item['cluster'], target, 'Giữ tâm')
                target += 1
    elif current.get('merged', 0):
        used = {item[k] for item in current['audit'] for k in ('cluster_a','cluster_b')}
        kept = [j for j in range(len(current['before_centers'])) if j not in used]
        for target, old in enumerate(kept):
            add(old, target, 'Giữ tâm')
        for target, item in enumerate(current['audit'], start=len(kept)):
            add(f"{item['cluster_a']} + {item['cluster_b']}", target, 'Gộp có trọng số')
    elif current.get('removed', 0) and previous is not None:
        counts = np.bincount(previous['labels'], minlength=len(previous['centers']))
        keep = counts >= max(theta_N, 1)
        if not keep.any():
            keep[counts.argmax()] = True
        target = 0
        for old, retained in enumerate(keep):
            add(old, target if retained else '—', 'Giữ tâm' if retained else 'Loại cụm nhỏ')
            target += int(retained)
    return rows


@st.cache_data(max_entries=4, show_spinner=False)
def simulation_features(rgb, space, use_xy, xy_weight):
    return image_to_features(rgb, space, use_xy, xy_weight)


def render_simulation(rgb, params, signature, source_preview=None):
    st.caption('Tiến: thực hiện một thao tác. Lùi: xem lại. Đổi ảnh/tham số: bắt đầu lại.')
    X = simulation_features(rgb, params['space'], params['use_xy'], params['xy_weight'])
    if st.session_state.get('sim_key') != signature:
        st.session_state.pop('sim_engine', None)
        st.session_state.sim_frames = []
        st.session_state.sim_index = 0
        st.session_state.sim_key = signature
    a, b, c = st.columns(3)
    reset = a.button('Khởi tạo / bắt đầu lại', key='sim_reset', width='stretch')
    if reset:
        options = {k: params[k] for k in ('K','init_k','theta_N','theta_S','theta_c','L','max_iter','seed')}
        engine = isodata_steps(X, **options, tol=.1)
        try:
            first = next(engine)
        except ValueError as exc:
            st.error(str(exc))
            return
        st.session_state.sim_engine = engine
        st.session_state.sim_frames = [first]
        st.session_state.sim_index = 0
    frames = st.session_state.sim_frames
    index = st.session_state.sim_index
    if b.button('Lùi một bước', key='sim_back', disabled=index == 0, width='stretch'):
        index -= 1
    if c.button('Tiến một bước', key='sim_next', type='primary', width='stretch',
                disabled=not frames or (index == len(frames)-1 and frames[-1]['stage']=='Kết quả cuối')):
        if index == len(frames)-1:
            frames.append(next(st.session_state.sim_engine))
        index += 1
    st.session_state.sim_index = index
    if index != st.session_state.get('sim_rendered_index', -1):
        st.session_state.sim_rendered_index = index
        st.rerun()
    if not frames:
        st.info('Bấm Khởi tạo, rồi Tiến một bước để quan sát từng phép tính.')
        return
    current = frames[index]
    for step, frame in enumerate(frames):
        annotate(frame, frames[step-1] if step else None, X, params['theta_N'], step)
    render_trace(frames, index, rgb)
    st.markdown(f"### {current['stage']} · vòng {current['iteration']}")
    columns = {'rgb':['R','G','B'], 'lab':['L (8-bit)','a (8-bit)','b (8-bit)'], 'gray':['Mức xám']}[params['space']]
    if params['use_xy']:
        columns = columns + ['X × trọng số', 'Y × trọng số']
    st.caption(f"Bước {index} · {len(current['centers'])} tâm · ảnh tính toán {rgb.shape[1]} × {rgb.shape[0]} pixel")
    st.dataframe(pd.DataFrame(current['centers'], columns=columns).rename_axis('Tâm'), alt='Tọa độ tâm sau thao tác hiện tại')
    if params['space']=='lab':
        st.caption('L: độ sáng (0 tối → 255 sáng). a: dưới 128 thiên xanh lá, trên 128 thiên đỏ. b: dưới 128 thiên xanh lam, trên 128 thiên vàng. Đây là màu của tâm, không phải tham số nhập; L này khác L = số cặp gộp tối đa.')
    explanations = {
        'Khởi tạo tâm':'Tâm được chọn bằng k-means++ từ dữ liệu; seed cố định cho cùng cách khởi tạo. Chưa phải trung bình cụm.',
        'Gán cụm':'Chỉ đổi nhãn pixel theo tâm gần nhất. Bước này KHÔNG thay đổi giá trị L, a, b của các tâm.',
        'Loại cụm nhỏ và gán lại':'Tâm cụm bị loại được bỏ khỏi danh sách; các tâm còn lại giữ giá trị nhưng có thể được đánh lại số hàng.',
        'Cập nhật tâm':'Mỗi thành phần của tâm mới là trung bình thành phần tương ứng của các pixel trong cụm. Giá trị có thể tăng hoặc giảm; không bắt buộc tăng đều.',
        'Xét tách cụm':'Tâm đủ điều kiện được thay bằng hai tâm ± 0,5σ ở chiều phân tán lớn nhất. Các hàng sau đó có thể đổi số.',
        'Xét gộp cụm':'Tâm mới là trung bình có trọng số số pixel. Code giữ các tâm không gộp trước, đưa tâm gộp xuống cuối nên thứ tự hàng thay đổi.',
        'Kết quả cuối':'Gán nhãn cuối theo các tâm đã học; không khởi tạo ngẫu nhiên lại.'}
    st.write(explanations.get(current['stage'],'Vòng cuối không xét tách/gộp.'))
    if index and current['stage']=='Cập nhật tâm':
        delta = current['centers']-frames[index-1]['centers']
        with st.expander('Tâm đổi bao nhiêu so với bước trước?'):
            st.dataframe(pd.DataFrame(delta,columns=['Δ '+c for c in columns]).rename_axis('Tâm'),alt='Chênh lệch từng thành phần tâm sau bước tính trung bình')
    mapping = center_mapping(current, frames[index-1] if index else None, params['theta_N'])
    if mapping:
        st.caption('Số hàng là ID tạm tại mỗi trạng thái. Dùng bảng đối chiếu để theo dõi sau khi thay cấu trúc cụm.')
        st.table(pd.DataFrame(mapping),alt='Đối chiếu tâm cũ với tâm mới sau loại, tách hoặc gộp')
    with st.expander('Giải thích Lab và thứ tự các bước'):
        st.markdown('**Lab 8-bit OpenCV:** L* = L × 100/255; a* = a − 128; b* = b − 128. Ví dụ (139,135,144) tương ứng khoảng (54,51; 7; 16). Cập nhật lấy trung bình từng chiều. Tách dịch một chiều. Gộp lấy trung bình có trọng số. Không sắp tăng dần theo L/a/b.')
        st.markdown('Khởi tạo → Gán → Loại nhỏ/gán lại → Cập nhật → Xét tách **hoặc** gộp → Vòng sau. Nhánh tách/gộp phụ thuộc số tâm và số vòng. Bấm vào tiêu đề cột chỉ sắp xếp bảng hiển thị, không thay đổi thuật toán.')
        st.markdown('[Quy ước Lab 8-bit của OpenCV](https://docs.opencv.org/4.10.0/de/d25/imgproc_color_conversions.html)')
    if current['stage'] == 'Cập nhật tâm':
        st.latex(r'\mu_j = \frac{1}{n_j}\sum_{x_i\in C_j} x_i')
        st.write(f"Dịch chuyển tâm lớn nhất: {current['shift']:.4f}")
    elif current['stage'] == 'Gán cụm':
        st.latex(r'c_i = \arg\min_j \|x_i-\mu_j\|^2')
    elif 'removed' in current:
        st.write(f"Loại {current['removed']} cụm có ít hơn θN={params['theta_N']} pixel (cụm rỗng luôn bị loại; giữ ít nhất một cụm).")
    if 'before_centers' in current:
        st.write(f"Số tâm: {len(current['before_centers'])} → {len(current['centers'])}. {current['events']}")
        st.dataframe(pd.DataFrame(current['before_centers'], columns=columns).rename_axis('Tâm trước thao tác'), alt='Tâm trước khi xét tách hoặc gộp')
        if current['audit']:
            details = pd.DataFrame(current['audit']).rename(columns={
                'cluster':'Cụm','count':'Số pixel','axis':'Chiều tách (axis)',
                'sigma_max':'Độ lệch chuẩn lớn nhất','theta_S':'Ngưỡng θS',
                'D_j':'Khoảng cách TB cụm','D_avg':'Khoảng cách TB toàn ảnh',
                'condition_b':'Đạt điều kiện phụ','accepted':'Được tách',
                'cluster_a':'Cụm A','cluster_b':'Cụm B','distance':'Khoảng cách tâm',
                'theta_c':'Ngưỡng θc','count_a':'Pixel A','count_b':'Pixel B','new_center':'Tâm sau gộp'})
            st.dataframe(details, hide_index=True, alt='Điều kiện tách của từng cụm hoặc cặp gộp thực sự được chọn')
        if current['stage'] == 'Xét tách cụm':
            st.caption('accepted=True: sigma_max > θS, ít nhất 2 điểm, và [(D_j > D_avg và n_j > 2(θN+1)) hoặc Nc ≤ K/2]. Tách theo axis: tâm mới = tâm cũ ± 0,5 × sigma_max. ID cụm chỉ có ý nghĩa trong trạng thái hiện tại.')
        if current['stage'] == 'Xét gộp cụm':
            st.latex(r'\mu_{ab}=\frac{n_a\mu_a+n_b\mu_b}{n_a+n_b}')
            st.caption('Chọn cặp tâm gần nhất có khoảng cách < θc, tối đa L cặp không trùng cụm. Bảng chỉ liệt kê cặp được gộp; bảng rỗng nghĩa không gộp cặp nào.')
        st.info('Đã xét tách/gộp. Bấm Tiến một bước để gán pixel theo các tâm hiện tại; ảnh mới sẽ xuất hiện ở bước có nhãn.')
    labels = current['labels']
    last_labelled = next((f for f in reversed(frames[:index]) if f['labels'] is not None), None)
    left, right = st.columns(2)
    with left:
        source = rgb if source_preview is None else source_preview
        st.image(source, caption=f'Ảnh nguồn · bản xem {source.shape[1]} × {source.shape[0]}', width='stretch', output_format='PNG', alt='Ảnh nguồn đọc riêng, không lấy từ ảnh mô phỏng thu nhỏ')
    with right:
        if labels is not None:
            st.image(features_to_image(labels, current['centers'], rgb.shape[:2], params['space']),
                     caption=f"{current['stage']} · {rgb.shape[1]} × {rgb.shape[0]}", width='content', output_format='PNG', alt='Kết quả đúng bước hiện tại, không kéo giãn vượt kích thước pixel')
            st.caption('Kết quả hiển thị đúng độ phân giải, không kéo ảnh nhỏ đầy khung. Muốn thêm chi tiết thực, tăng cạnh xử lý lên 800 rồi khởi tạo lại; màu vẫn được giản lược theo cụm.')
        else:
            st.write('Chưa có ảnh phân cụm mới ở bước này. Xem bảng tâm phía trên.')
    if last_labelled is not None:
        with st.expander('Ảnh của bước có nhãn trước đó'):
            st.image(features_to_image(last_labelled['labels'],last_labelled['centers'],rgb.shape[:2],params['space']),
                     width='content',output_format='PNG',alt='Ảnh trước đó đúng độ phân giải tính toán')
    if labels is not None:
        st.write(f"SSE trạng thái: {float(((X-current['centers'][labels])**2).sum()):,.2f}")
        with st.expander('Xem phép tính trên một pixel và một cụm'):
            pixel = st.number_input('Chỉ số pixel (thứ tự từng hàng)', 0, len(X)-1, 0, key='sim_pixel')
            distances = ((current['centers']-X[pixel])**2).sum(axis=1)
            st.write(f'Đặc trưng pixel {pixel}: {X[pixel].round(3).tolist()}; nhãn hiện tại: {int(labels[pixel])}.')
            st.dataframe(pd.DataFrame({'Tâm': range(len(distances)), 'Khoảng cách bình phương': distances}),
                         hide_index=True, alt='Khoảng cách bình phương từ pixel được chọn đến từng tâm')
            st.caption('Ở bước cập nhật tâm, nhãn vẫn giữ từ bước gán trước đó; tâm gần nhất mới sẽ được xét ở lần gán tiếp theo.')
            chosen = int(labels[pixel])
            members = X[labels == chosen]
            st.write(f'Cụm {chosen}: n={len(members)}; tổng vector={members.sum(axis=0).round(3).tolist()}; trung bình={members.mean(axis=0).round(3).tolist()}.')
        show_histograms(rgb, labels, params['space'], 'sim_hist')
    if current['stage']=='Kết quả cuối':
        st.success('Đã hội tụ') if current['converged'] else st.warning('Đã hết số vòng, chưa xác nhận hội tụ')


def comparison_rows(name, result):
    km = result['km']
    rows: list[dict[str, Any]] = [dict(image=name, method='ISODATA', centers=result['k'], occupied=result['occupied'],
                 iterations=result['iterations'], sse=result['sse'], time_s=result['elapsed'],
                 converged=result['converged']),
            dict(image=name, method='K-means', centers=result['k'], occupied=len(np.unique(km['labels'])),
                 iterations=km['iterations'], sse=km['sse'], time_s=km['elapsed'], converged=None)]
    for row, output in zip(rows, [result['output'], km['image']]):
        row['sse_per_pixel'] = row['sse']/len(result['labels'])
        row['mae_rgb_original'] = float(np.abs(output.astype(float)-result['original'].astype(float)).mean())
    return rows


def result_summary(rows, key='single'):
    a, b = rows
    for col, metric_key, title in zip(st.columns(3), ['sse_per_pixel','mae_rgb_original','time_s'],
                              ['Giữ đặc trưng · SSE/pixel', 'Giữ màu · MAE RGB', 'Thời gian · giây']):
        with col, st.container(border=True):
            st.markdown(f'**{title}**')
            st.write(f"ISODATA: {a[metric_key]:,.4f}")
            st.write(f"K-means: {b[metric_key]:,.4f}")
            same = np.isclose(a[metric_key], b[metric_key], rtol=1e-6, atol=1e-9)
            st.badge('Gần bằng nhau' if same else ('ISODATA thấp hơn' if a[metric_key]<b[metric_key] else 'K-means thấp hơn'), color='gray' if same else 'green')
    st.caption('Đánh giá riêng từng tiêu chí; không gộp thành điểm thắng chung. Thời gian chỉ là một lần đo. MAE RGB ở đây lấy ảnh gốc làm mốc, không phải cấu hình đầu tiên.')
    with st.expander('Kết luận theo tiêu chí · ưu điểm, hạn chế và lựa chọn', expanded=True):
        st.table(pd.DataFrame(evaluation_rows(rows)), alt='Đánh giá từng tiêu chí và giới hạn bằng chứng của ISODATA và K-means')
        goal = st.selectbox('Mục tiêu ưu tiên khi chọn thuật toán',
                            ['Giữ đặc trưng','Giữ màu hiển thị','Số tâm cố định','Khảo sát số cụm chưa rõ','Đúng đối tượng / ổn định'],key=key+'_goal')
        st.info(recommendation(rows,goal))
        st.download_button('Tải nhận xét theo tiêu chí',pd.DataFrame(evaluation_rows(rows)).to_csv(index=False).encode('utf-8-sig'),
                           file_name='nhan_xet_theo_tieu_chi.csv',mime='text/csv',key=key+'_verdict_download')


DISPLAY_COLUMNS = {'image':'Ảnh','method':'Phương pháp','centers':'Tâm cuối','occupied':'Cụm có pixel',
                   'iterations':'Vòng','sse':'SSE','time_s':'Thời gian (s)','converged':'Hội tụ',
                   'sse_per_pixel':'SSE / pixel','mae_rgb_original':'MAE RGB so ảnh gốc'}


def render_comparison(rgb, params, signature, root, samples, size, min_percent):
    render_experiments(rgb, params, signature, min_percent)
    st.subheader('Histogram và so sánh trên cùng tập ảnh', anchor=False)
    comparison_guide()
    metric_guide()
    st.caption('Bảng bên dưới dùng một seed: cùng ảnh đã resize, đặc trưng và giới hạn vòng. K-means chạy một khởi tạo, K bằng số tâm cuối ISODATA trên từng ảnh; không có nghĩa cùng tâm khởi tạo. Tol ISODATA=0,1, K-means=0,0001. Mở thí nghiệm nhiều seed phía trên để đánh giá ổn định; SSE không phải độ chính xác vật thể.')
    if st.button('Phân tích ảnh đang chọn', key='hist_run', type='primary'):
        try:
            with st.spinner('Đang chạy hai thuật toán…'):
                st.session_state.hist_result = segment_image(rgb, **{**params, 'compare': True})
                st.session_state.hist_key = signature
        except ValueError as exc:
            st.error(str(exc))
    if st.session_state.get('hist_key') == signature:
        result = st.session_state.hist_result
        for column, label, picture in zip(st.columns(3), ['Đầu vào', 'ISODATA', 'K-means'],
                                           [rgb, result['output'], result['km']['image']]):
            with column, st.container(border=True):
                st.markdown(f'**{label}**')
                display_image(picture, width='stretch', alt=label+' trên cùng ảnh đầu vào')
        rows = comparison_rows('Ảnh hiện tại', result)
        result_summary(rows)
        st.dataframe(pd.DataFrame(rows).rename(columns=DISPLAY_COLUMNS), hide_index=True,
                     alt='So sánh SSE, số vòng và thời gian hai thuật toán trên cùng ảnh')
        st.caption('converged trống ở K-means: hàm hiện tại không trả về cờ hội tụ. Thời gian là số đo của lần tính đã lưu.')
        if result['km']['iterations'] >= params['max_iter']:
            st.warning('K-means đã chạy tới giới hạn vòng. Cần thử thêm vòng và nhiều khởi tạo trước khi quy kết sai số cao là nhược điểm chung của thuật toán.')
        channel = st.selectbox('Kênh RGB để đối chiếu đầu vào và đầu ra', ['R','G','B'], key='compare_channel')
        axis = ['R','G','B'].index(channel)
        table = histogram_table(rgb[..., axis]).rename(columns={'Số pixel': 'Đầu vào'})
        table['ISODATA'] = histogram_table(result['output'][..., axis])['Số pixel']
        table['K-means'] = histogram_table(result['km']['image'][..., axis])['Số pixel']
        st.bar_chart(table, x='Mức đầu bin', y=['Đầu vào','ISODATA','K-means'], stack=False,
                     alt='Histogram RGB cùng bin và cùng số pixel của ảnh gốc cùng hai ảnh kết quả')
        st.caption('Đầu ra dùng màu tâm nên histogram thường tập trung ở ít mức hơn. Đỉnh histogram không đồng nghĩa số cụm: nhiều tâm có thể chung một bin hoặc cùng giá trị trên một kênh.')
        method = st.radio('Phân tích pixel trong cụm của', ['ISODATA','K-means'], horizontal=True, key='hist_method')
        labels = result['labels'] if method=='ISODATA' else result['km']['labels']
        show_histograms(rgb, labels, params['space'], 'compare_hist_'+method)
        st.caption('Nhãn 0 của ISODATA không nhất thiết tương ứng nhãn 0 của K-means. Dùng vị trí pixel và phân bố để đối chiếu.')
    st.divider()
    selection = st.multiselect('Tập ảnh dùng chung cho hai phương pháp', list(samples),
                               default=list(samples)[5:8], key='batch_images')
    batch_key = (signature, tuple(selection))
    if st.button('So sánh cả tập ảnh', key='batch_run', disabled=not selection):
        rows, images = [], {}
        progress = st.progress(0)
        try:
            for index, label in enumerate(selection):
                image, _ = decode_image((root/'images'/samples[label]).read_bytes(), size)
                settings = {**params, 'compare': True, 'theta_N': max(1, int(image.shape[0]*image.shape[1]*min_percent/100))}
                result = segment_image(image, **settings)
                pair = comparison_rows(label, result)
                for row in pair:
                    row.update(pixels=int(image.shape[0]*image.shape[1]), space=params['space'],
                               seed=params['seed'], theta_N=settings['theta_N'], K=params['K'], init_k=params['init_k'])
                    row.update(theta_S=params['theta_S'], theta_c=params['theta_c'], L=params['L'],
                               max_iter=params['max_iter'], use_xy=params['use_xy'], xy_weight=params['xy_weight'],
                               min_percent=min_percent, max_size=size,
                               tolerance=.1 if row['method']=='ISODATA' else .0001)
                    row['sse_per_pixel'] = row['sse']/row['pixels']
                rows.extend(pair)
                images[label] = (image, result['output'], result['km']['image'])
                progress.progress((index+1)/len(selection))
            st.session_state.batch_result = (pd.DataFrame(rows), images)
            st.session_state.batch_key = batch_key
        except (ValueError, OSError) as exc:
            st.error(str(exc))
    if st.session_state.get('batch_key') == batch_key:
        table, images = st.session_state.batch_result
        st.dataframe(table[list(DISPLAY_COLUMNS)].rename(columns=DISPLAY_COLUMNS), hide_index=True, alt='Kết quả từng thuật toán trên từng ảnh của cùng tập thử nghiệm')
        st.caption('Bảng hiển thị các chỉ số chính; CSV giữ đầy đủ cấu hình, seed và ngưỡng để tái lập.')
        st.download_button('Tải bảng so sánh CSV', table.to_csv(index=False).encode('utf-8-sig'),
                           file_name='isodata_kmeans_same_images.csv', mime='text/csv')
        label = st.selectbox('Xem cặp kết quả trong tập ảnh', list(images), key='batch_preview')
        result_summary(table[table['image']==label].to_dict('records'),key='batch')
        for column, title, picture in zip(st.columns(3), ['Ảnh gốc','ISODATA','K-means'], images[label]):
            with column, st.container(border=True):
                display_image(picture, caption=title, width='stretch', alt=f'{title} của {label}')
        st.caption('Đọc theo từng cặp trên cùng ảnh. Không cộng SSE khác kích thước/không gian màu để kết luận phương pháp nào tốt hơn. Bộ ảnh hiện tại không có nhãn chuẩn đối tượng.')
