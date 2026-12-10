"""Show actual state transitions without inserting extra algorithm steps."""
import numpy as np
import streamlit as st
from core.utils import features_to_image


def output_for(frame, shape, space):
    if frame is None or frame['labels'] is None:
        return None
    return features_to_image(frame['labels'], frame['centers'], shape, space)


def changed_pixels(before, after):
    return np.any(before != after, axis=2)


def render_step_view(frames, index, rgb, space):
    current = frames[index]
    previous = frames[index-1] if index else None
    old_count = len(previous['centers']) if previous is not None else 0
    st.caption(f"Số tâm: {old_count} → {len(current['centers'])} · tách {current.get('split',0)} · gộp {current.get('merged',0)} · loại {current.get('removed',0)}")
    if current['labels'] is None:
        left,right = st.columns(2)
        for col,frame,title in ((left,previous,'Tâm trước thao tác'),(right,current,'Tâm sau thao tác')):
            with col:
                st.markdown(f'**{title}**')
                if frame is None:
                    st.write('Chưa có tâm trước khởi tạo.')
                    continue
                centers=frame['centers']
                palette=features_to_image(np.arange(len(centers)),centers,(1,len(centers)),space)
                swatches=np.repeat(np.repeat(palette,40,axis=0),40,axis=1)
                st.image(swatches,width='content',caption='Mỗi ô là màu một tâm, theo thứ tự hàng 0, 1, 2…',alt=title)
        st.info('Đây là bảng màu tâm, chưa phải ảnh phân cụm mới. Bấm Tiến để gán pixel theo các tâm này. Màu tâm là màu đại diện; nếu dùng XY, bảng màu không thể hiện tọa độ vị trí.')
        return
    reference=next((f for f in reversed(frames[:index]) if f['labels'] is not None),None)
    before=output_for(reference,rgb.shape[:2],space)
    after=output_for(current,rgb.shape[:2],space)
    left,right=st.columns(2)
    with left:
        st.image(rgb if before is None else before,width='content',output_format='PNG',
                 caption='Ảnh đầu vào · chưa gán cụm' if reference is None else f"Trước · trạng thái có nhãn gần nhất: {reference['stage']}",
                 alt='Ảnh trước thao tác hoặc ảnh đầu vào khi chưa có kết quả')
    with right:
        st.image(after,width='content',output_format='PNG',caption=f"Sau · {current['stage']}",alt='Ảnh được dựng từ đúng nhãn và tâm hiện tại')
    st.caption('Hai ảnh cùng độ phân giải tính toán, không phóng ảnh nhỏ vượt kích thước thật. Khi vừa qua tách/gộp, ảnh bên trái là trạng thái có nhãn gần nhất trước thao tác đó.')
    if before is not None:
        mask=changed_pixels(before,after)
        st.write(f'Pixel đổi màu hiển thị: **{mask.sum():,} / {mask.size:,} ({mask.mean():.2%})** so với ảnh bên trái.')
        st.caption('Đo thay đổi màu RGB sau dựng ảnh, không phải tỷ lệ đổi nhãn. Cập nhật tâm có thể đổi màu dù nhãn giữ nguyên; làm tròn màu cũng có thể che thay đổi nhỏ của tâm.')
        if st.checkbox('Đánh dấu vị trí đổi màu',key='sim_show_changes'):
            overlay=rgb.copy()
            overlay[mask]=[255,0,180]
            st.image(overlay,width='content',caption='Màu hồng: pixel đổi màu hiển thị giữa hai ảnh trên',alt='Vị trí thay đổi giữa hai trạng thái có nhãn')
