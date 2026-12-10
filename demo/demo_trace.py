"""Incremental simulation diagnostics; no clustering is rerun for inspection."""
import numpy as np
import pandas as pd
import streamlit as st


def annotate(frame, previous, X, theta_n, step):
    if 'trace_ids' in frame:
        return
    count = len(frame['centers'])
    parents = [[j] for j in range(count)]
    if previous is None:
        parents = [[] for _ in range(count)]
    elif frame.get('split', 0):
        parents = []
        for row in frame['audit']:
            parents.extend([[row['cluster']]] * (2 if row['accepted'] else 1))
    elif frame.get('merged', 0):
        pairs = [[r['cluster_a'], r['cluster_b']] for r in frame['audit']]
        used = {j for pair in pairs for j in pair}
        parents = [[j] for j in range(len(previous['centers'])) if j not in used] + pairs
    elif frame.get('removed', 0):
        counts = np.bincount(previous['labels'], minlength=len(previous['centers']))
        keep = counts >= max(1, theta_n)
        if not keep.any():
            keep[counts.argmax()] = True
        parents = [[int(j)] for j in np.flatnonzero(keep)]
    ids, origins, links = [], [], []
    for j, source in enumerate(parents):
        unchanged = previous is not None and len(source)==1 and parents.count(source)==1
        ids.append(previous['trace_ids'][source[0]] if unchanged else f'S{step}.C{j}')
        origins.append(set().union(*(previous['trace_origins'][p] for p in source)) if source else {j})
        links.append(', '.join(previous['trace_ids'][p] for p in source) if source else 'Khởi tạo')
    frame.update(trace_ids=ids, trace_origins=origins, trace_parents=links)
    labels = frame['labels']
    if labels is not None and previous is not None and previous['labels'] is not None and np.array_equal(labels,previous['labels']):
        frame['labels'] = previous['labels']
    frame['trace_sse'] = None if labels is None else float(np.sum((X-frame['centers'][labels])**2)/len(X))


def jump_to_saved_step():
    st.session_state.sim_index = st.session_state.trace_step


def render_trace(frames, index, rgb):
    with st.expander('Lịch sử bước và phân tích nhánh cụm', expanded=False):
        table = pd.DataFrame([{'Bước': i, 'Vòng': f['iteration'], 'Thao tác': f['stage'],
                              'Số tâm': len(f['centers']), 'SSE / pixel': f['trace_sse'],
                              'Tách': f.get('split',0), 'Gộp': f.get('merged',0)} for i,f in enumerate(frames)])
        a,b = st.columns(2)
        a.line_chart(table,x='Bước',y='Số tâm',alt='Số tâm qua từng bước đã thực hiện')
        measured = table.dropna(subset=['SSE / pixel'])
        if len(measured):
            b.scatter_chart(measured,x='Bước',y='SSE / pixel',alt='Sai số ở các bước có nhãn thực sự')
        else:
            b.info('SSE xuất hiện sau bước gán cụm đầu tiên.')
        st.caption('SSE chỉ đo khi có nhãn; không tự gán lại ở bước tách/gộp. Số cụm thay đổi nên SSE không bắt buộc giảm suốt quá trình.')
        st.session_state.trace_step = index
        st.selectbox('Xem lại bước đã thực hiện',range(len(frames)),
                     format_func=lambda i:f"{i} · {frames[i]['stage']}",key='trace_step',on_change=jump_to_saved_step)
        show_branch = st.checkbox('Phân tích sâu: tô sáng nhánh cụm',key='trace_show_branch')
        if show_branch:
            st.caption('Ảnh định vị cụm: giữ màu gốc bên trong nhánh, làm tối phần còn lại còn 15%. Không phải ảnh khởi tạo hay ảnh kết quả phân cụm.')
            root = st.selectbox('Theo dõi từ tâm khởi tạo',range(len(frames[0]['centers'])),key='trace_root')
            frame = frames[index]
            descendants = [j for j,origins in enumerate(frame['trace_origins']) if root in origins]
            rows = [{'Hàng hiện tại':j,'ID xuyên suốt':frame['trace_ids'][j],
                     'Từ tâm':frame['trace_parents'][j], 'Nguồn khởi tạo':', '.join(map(str,sorted(frame['trace_origins'][j])))} for j in descendants]
            if rows:
                st.table(pd.DataFrame(rows),alt='Các tâm kế thừa tâm khởi tạo được chọn')
            else:
                st.info('Nhánh tâm này đã bị loại. Pixel của nó được gán lại cho những tâm còn lại.')
            if frame['labels'] is not None:
                mask = np.isin(frame['labels'],descendants).reshape(rgb.shape[:2])
                picture = (rgb.astype(float)*.15).astype(np.uint8)
                picture[mask] = rgb[mask]
                st.image(picture,width='content',caption=f'Pixel thuộc các tâm kế thừa: {mask.sum():,} ({mask.mean():.1%})',alt='Vùng sáng thuộc nhánh tâm đang theo dõi')
            st.caption('Theo dõi quan hệ tâm, không phải danh tính cố định của pixel. Sau gộp, một tâm có thể mang nhiều nguồn khởi tạo; sau gán, pixel có thể chuyển nhánh.')
        st.download_button('Tải diễn biến CSV',table.to_csv(index=False).encode('utf-8-sig'),'dien_bien_isodata.csv','text/csv',key='trace_csv')
