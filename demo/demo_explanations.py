"""Vietnamese explanations shared by the learning views."""
import streamlit as st


def parameter_guide(params):
    with st.expander('Đọc cấu hình · Ý nghĩa và tác động của từng tham số', icon=':material/help:'):
        st.markdown('**Ba số khác nhau:** K định hướng điều khiển nhánh tách/gộp; init_k là số tâm xuất phát; số cụm cuối là kết quả quan sát.')
        st.markdown('''| Tham số | Ý nghĩa | Khi thay đổi |
|---|---|---|
| RGB / Lab / Xám | Không gian đo khoảng cách giữa pixel | RGB dùng ba kênh màu; Lab dùng biểu diễn OpenCV 8-bit; Xám bỏ thông tin màu. Không so trực tiếp SSE khác không gian. |
| K | Số cụm định hướng | Đổi lịch xét tách/gộp; không ép đầu ra đúng K. |
| Khởi tạo bằng K / init_k | Số tâm lúc bắt đầu | Bật thì kéo K đổi cả khởi tạo; tắt để khảo sát K riêng. |
| θS | Ngưỡng độ lệch chuẩn để xét tách | Giảm làm tách dễ đạt hơn; còn các điều kiện khác nên ảnh có thể không đổi. |
| θc | Ngưỡng khoảng cách hai tâm để gộp | Tăng cho phép gộp nhiều cặp hơn; có thể mất sắc độ và chi tiết. |
| % pixel / θN | Ngưỡng số pixel tối thiểu của cụm | Tăng có thể loại nhóm nhỏ. Pixel được gán lại, không bị xóa. |
| L | Số cặp gộp tối đa mỗi vòng xét gộp | Tăng cho phép gộp nhanh hơn; 0 tắt gộp. |
| Số vòng tối đa | Giới hạn tính toán | Thêm vòng có thể giúp ổn định; không bảo đảm hội tụ hoặc chất lượng cao hơn. |
| Cạnh xử lý | Kích thước ảnh sau thu nhỏ | Lớn giữ nhiều chi tiết nhưng tốn tính toán; đổi kích thước cũng đổi dữ liệu. |
| XY / trọng số | Bổ sung vị trí chuẩn hóa vào đặc trưng | Trọng số lớn ưu tiên vị trí hơn; không bảo đảm cụm liền mạch hoặc đúng vật thể. |
| Seed | Điều khiển ngẫu nhiên khi khởi tạo | Giữ cố định khi khảo sát một yếu tố; dùng nhiều seed để đánh giá ổn định. |
| So sánh K-means | Chạy thêm đối chứng | Không thay đổi ảnh ISODATA. |''')
        st.caption(f"Cấu hình hiện tại: K={params['K']} · init_k={params['init_k']} · θN={params['theta_N']} pixel · θS={params['theta_S']:g} · θc={params['theta_c']:g} · L={params['L']} · seed={params['seed']}")
        st.latex(r'\theta_N=\max(1,\lfloor N\times p/100\rfloor)')


def comparison_guide():
    with st.expander('So sánh thế nào cho đúng? · Tiêu chí và các tình huống', icon=':material/balance:'):
        st.markdown('''| Phương diện | Cách đọc | Trường hợp phù hợp |
|---|---|---|
| Giữ đặc trưng | SSE/pixel nhỏ hơn trên cùng ảnh, đặc trưng và ngân sách cụm | Lượng tử hóa màu: chọn kết quả có sai số nhỏ hơn nếu mục tiêu là giữ màu. |
| Giữ màu ảnh hiển thị | MAE RGB so với ảnh gốc nhỏ hơn | Đo độ gần màu sau chuyển đổi và làm tròn; không đánh giá nhận diện vật thể. Xám chủ động bỏ màu nên cần đọc trong đúng mục tiêu. |
| Số cụm | K-means giữ số tâm yêu cầu; ISODATA điều chỉnh bằng ngưỡng | Biết trước số màu cần dùng: K-means dễ kiểm soát. Chưa rõ số nhóm: ISODATA cho phép khảo sát tách/gộp, không tự chứng minh K tối ưu. |
| Thời gian | Đo lặp lại cùng máy, cùng ảnh; báo trung vị | Một lần đo chỉ tham khảo. K-means ít cơ chế hơn nhưng không mặc định luôn nhanh hơn trên mọi cấu hình. |
| Nhóm nhỏ | Xem vùng pixel và histogram trước/sau loại cụm | ISODATA có cơ chế loại cụm nhỏ; hữu ích nếu nhóm nhỏ là nhiễu, có hại nếu đó là vật cần giữ. |
| Độ ổn định | Chạy nhiều seed; xem độ phân tán SSE, số cụm và ARI giữa các lần | Cả hai phụ thuộc khởi tạo. Một seed chưa đủ xếp hạng. |
| Đúng vật thể | Cần nhãn chuẩn; dùng ARI với nhãn chuẩn hoặc IoU sau ghép nhãn phù hợp | Chưa có ground truth thì chưa thể kết luận phương pháp nào nhận diện tốt hơn. |
| Histogram | Đọc độ rộng và độ chồng lấn trên từng kênh cùng vùng pixel | Nhiều đỉnh không có nghĩa nhiều vật; histogram không giữ thông tin vị trí. |''')
        st.markdown('**Cách kết luận:** “Trên ảnh A, cùng đặc trưng và cùng số tâm cuối, phương pháp X có SSE/pixel thấp hơn. Kết luận này nói về độ giữ đặc trưng; nhóm chưa có nhãn chuẩn để kết luận độ đúng đối tượng.”')


def metric_guide():
    with st.expander('Từ điển chỉ số · Đọc bảng và điều kiện tách/gộp'):
        st.markdown('''- **SSE:** tổng bình phương khoảng cách pixel–tâm trong không gian đang dùng. **SSE/pixel = SSE/N**, vẫn phụ thuộc không gian và trọng số XY.
- **MAE RGB so ảnh gốc:** trung bình độ lệch tuyệt đối trên ba kênh, thang 0–255; 0 là khớp màu hoàn toàn. Khác MAE trong khảo sát tham số, vốn lấy cấu hình đầu tiên làm mốc.
- **Tâm cuối / cụm có pixel:** số tâm trả về / số nhãn thực sự được sử dụng; có thể khác khi tâm rỗng.
- **Vòng / thời gian (s):** số vòng đã chạy / thời gian riêng thuật toán, không gồm dựng giao diện.
- **Hội tụ:** thỏa tiêu chí dừng; không bảo đảm tối ưu toàn cục. K-means để trống vì hàm hiện tại không trả cờ này.
- **sigma_max:** độ lệch chuẩn lớn nhất theo các chiều của một cụm; **axis:** chiều được chọn để tách.
- **D_j / D_avg:** khoảng cách trung bình trong cụm / toàn ảnh có trọng số theo số pixel.
- **condition_b:** điều kiện phụ cho tách; **accepted:** có đủ toàn bộ điều kiện để tách hay không.
- **distance / count_a / count_b:** khoảng cách hai tâm / số pixel của từng cụm trước gộp.
- **ARI giữa hai lần chạy:** 1 là cùng phân hoạch dù đổi tên nhãn; không phải accuracy nếu không so với nhãn chuẩn.''')
