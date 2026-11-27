# Hướng dẫn báo cáo và vấn đáp ISODATA

## Chuẩn bị cho buổi báo cáo ngày 20 tháng 11 năm 2026

Tài liệu dành cho trưởng nhóm báo cáo chính của nhóm 3 sinh viên, môn Xử lý ảnh và Thị giác máy tính. Mục tiêu là giải thích được thuật toán, trình diễn đúng kết quả và trả lời trung thực về giới hạn của bài làm.

**Kết luận cần nhớ:** dự án đã có lõi ISODATA tự cài đặt, baseline K-means, kiểm thử, ảnh thực nghiệm và demo web. Việc đổi K mà ảnh giống nhau không tự động là lỗi. K định hướng khác số tâm ban đầu và số cụm cuối; demo mới hiển thị cả ba giá trị và cho khảo sát chúng riêng biệt.

**Thay đổi lần này:** bổ sung 3 ảnh thực có nguồn, 2 ảnh tổng hợp; tùy chọn khởi tạo theo K; khảo sát 4 cấu hình cạnh nhau; số đo khác biệt ảnh và phân hoạch; hiển thị đường biên cụm; tải toàn bộ khảo sát dưới dạng ZIP. Không thay quy tắc lõi ISODATA để tạo ra kết quả khác một cách giả tạo.

**Phạm vi số liệu:** 8 khảo sát, mỗi khảo sát 4 cấu hình, dùng một seed trên mỗi cấu hình. Đây là kiểm chứng cho demo, không phải tìm tham số tối ưu hay chứng minh ưu thế tổng quát. Kích thước xử lý tối đa 200 pixel, pipeline của web app; các bảng batch cũ có thể khác vì tiền xử lý khác.

### Cách sử dụng tài liệu tối nay

1. Đọc trang 2–5 để nắm liên kết công thức và nguyên nhân K ít tác động.
2. Chạy demo theo trang 8–11, giữ đúng ảnh và cấu hình được ghi.
3. Tập bài nói ở trang 12, nhờ hai thành viên hỏi theo trang 13–14.
4. Dùng danh sách kiểm tra và phương án dự phòng ở trang 15 trước khi đến lớp.

### Điều không nên khẳng định

- Không nói ISODATA luôn tốt hơn K-means hoặc luôn tìm đúng số đối tượng.
- Không gọi SSE, Silhouette hoặc ARI giữa hai lần chạy là độ chính xác nhận diện vật thể.
- Không nói số cụm đứng yên đồng nghĩa đã hội tụ.
- Không giấu lần hết số vòng hoặc dùng ảnh khác cấu hình với bảng số liệu.

Tệp bằng chứng nằm trong `results/report_20261120/`: ảnh PNG, ZIP theo khảo sát và `evidence.json`. Tài liệu này là bản chuẩn bị thuyết trình, không thay thế yêu cầu biểu mẫu của giảng viên.

<!-- pagebreak -->
## 1 Bản chất bài toán và chuỗi công thức

Ảnh được chuyển thành N điểm trong không gian đặc trưng. Với RGB, mỗi điểm xᵢ có 3 tọa độ màu; với xám có 1 tọa độ; thêm XY thì có thêm 2 tọa độ vị trí. N là số pixel sau thu nhỏ. Cụm là nhóm pixel có đặc trưng gần nhau, chưa phải tên đối tượng.

**Ký hiệu:** Cⱼ là tập điểm của cụm j; nⱼ là số điểm; μⱼ là tâm; N_c là số tâm đang có; K là định hướng; K₀=`init_k` là số tâm ban đầu. Không dùng ba ký hiệu cuối thay thế nhau.

### Từ khoảng cách đến nhãn

`d²(xᵢ, μⱼ) = tổng theo r của (xᵢᵣ − μⱼᵣ)²`

`nhãn(i) = chỉ số j làm d²(xᵢ, μⱼ) nhỏ nhất`

Với tâm cố định, mỗi điểm chọn tâm gần nhất. Dùng khoảng cách bình phương vẫn cho cùng lựa chọn với khoảng cách Euclid vì căn bậc hai tăng đơn điệu. Trong code: `pairwise_sq_dist` và `assign`.

### Từ nhãn đến tâm mới

`μⱼ = (tổng các xᵢ thuộc Cⱼ) / nⱼ`

Trung bình không phải công thức chọn tùy ý: nó làm tổng bình phương khoảng cách nhỏ nhất khi giữ nguyên các điểm thuộc cụm. Lấy đạo hàm theo μ của tổng ||xᵢ−μ||² và đặt bằng 0 cho ra công thức trung bình. Trong code: `update_centers`.

### Từ tâm đến sai số

`SSE = tổng theo j, tổng xᵢ thuộc Cⱼ của ||xᵢ − μⱼ||²`

Gán nhãn và cập nhật trung bình là hai bước tối ưu luân phiên khi cấu trúc cụm cố định. ISODATA bổ sung loại/tách/gộp nên không bảo đảm SSE giảm đơn điệu trên toàn bộ quá trình.

**Luồng một vòng:** gán điểm → loại cụm nhỏ và gán lại → cập nhật tâm → tính thống kê → xét tách hoặc gộp → kiểm tra dừng. Khi dừng, code gán nhãn cuối và tính lại `final_sse` đúng với nhãn trả về.

**Liên kết code:** ảnh và đặc trưng ở `core/utils.py`; vòng lặp và thao tác ở `core/isodata.py`; xử lý upload và hiển thị màu ở `demo/demo_backend.py`; điều khiển giao diện ở `streamlit_app.py`.

<!-- pagebreak -->
## 2 Vì sao cần ba loại thống kê khác nhau

**SSE** cộng bình phương độ lệch của mọi điểm trên mọi chiều. Nó đánh giá độ chặt tổng thể của phân hoạch trong không gian đang dùng.

**Dⱼ** là trung bình khoảng cách đến tâm trong cụm j: tổng ||xᵢ−μⱼ|| chia nⱼ. **D trung bình toàn cục** là tổng nⱼDⱼ chia N. Có trọng số để mỗi pixel có đóng góp như nhau; không để cụm 10 điểm nặng ngang cụm 10.000 điểm.

**σⱼᵣ** là độ lệch chuẩn theo chiều r trong cụm j: căn của trung bình (xᵢᵣ−μⱼᵣ)². Code chia nⱼ, không chia nⱼ−1. Đây là thống kê độ phân tán của chính cụm, không phải ước lượng mẫu không chệch.

**Liên hệ:** khi tâm đúng bằng trung bình của nhóm điểm, `SSE = tổng theo j của nⱼ × tổng theo r của σⱼᵣ²`. SSE gộp mọi chiều; sigma tách riêng từng chiều nên dùng để chọn hướng tách. Dⱼ không bằng căn(SSEⱼ/nⱼ) nói chung vì trung bình khoảng cách khác căn trung bình bình phương khoảng cách.

### Điều kiện tách đúng với bản cài đặt

Chọn r* có sigma lớn nhất. Phải có `sigma_max > θS`, có ít nhất hai điểm và thỏa ít nhất một trong hai nhánh:

- Cụm có Dⱼ lớn hơn D trung bình toàn cục **và** nⱼ > 2(θN+1).
- Hoặc tổng số cụm hiện tại N_c ≤ K/2.

Hai tâm đề xuất: `μ mới = μ cũ ± 0,5 × sigma_max` chỉ trên chiều r*. Các chiều còn lại giữ nguyên. Đây là tách theo một trục đặc trưng, không phải PCA. Vòng sau mới gán lại pixel và cập nhật tâm.

### Gộp và loại cụm

Gộp nếu hai tâm cách nhau nhỏ hơn θc; xét cặp gần nhất trước, tối đa L cặp, mỗi cụm tham gia tối đa một cặp trong vòng đó. Tâm gộp là `(nₐμₐ+nᵦμᵦ)/(nₐ+nᵦ)`, không lấy trung bình đều hai tâm nếu số điểm khác nhau.

Loại cụm ít hơn θN điểm; điểm của cụm được gán lại, không bị xóa khỏi ảnh. Code giữ ít nhất một tâm nếu mọi cụm đều nhỏ. Chi tiết nhỏ có ích cũng có thể bị mất vì thao tác này.

<!-- pagebreak -->
## 3 Ví dụ tính tay và điều kiện dừng

### Bốn điểm 0 2 8 10

1. Một cụm có tâm μ=(0+2+8+10)/4=5.
2. Độ lệch là −5, −3, 3, 5. SSE=25+9+9+25=68.
3. Khoảng cách trung bình D=(5+3+3+5)/4=4. Phương sai=68/4=17; sigma≈4,123.
4. Chọn K=4, θN=1, θS=3. N_c=1≤K/2 nên đủ nhánh ít cụm; sigma>3 nên được tách, dù Dⱼ bằng D trung bình toàn cục.
5. Tâm đề xuất là 5±0,5×4,123, tức khoảng 2,938 và 7,062.
6. Gán lại: {0,2} và {8,10}. Trung bình mới là 1 và 9. SSE mới=4.
7. Minh họa riêng bước gộp: nếu θc=9, khoảng cách tâm 8<9 nên có thể gộp về tâm 5; SSE trở lại 68.

Chạy `python -m scripts.demo_formulas` bằng venv để đối chiếu. Đây là chuỗi gọi từng khối nhằm giải thích công thức, không phải log của vòng lặp ISODATA hoàn chỉnh.

**Vì sao SSE tăng khi gộp?** Với hai nhóm cố định và các tâm là trung bình, phần tăng là `nₐnᵦ/(nₐ+nᵦ) × ||μₐ−μᵦ||²`. Ví dụ trên tăng 64. Công thức này giúp giải thích, nhưng code không dùng nó để quyết định gộp.

### Lịch tách gộp trong code

- Vòng cuối bỏ tách/gộp.
- Nếu N_c≤K/2: xét tách.
- Nếu vòng lẻ và N_c<2K: xét tách.
- Các trường hợp còn lại: xét gộp.

“Xét tách” không có nghĩa chắc chắn tách. K/2 và 2K là ngưỡng điều khiển, không phải ràng buộc cứng buộc số cụm nằm trong một khoảng.

### Khi nào code báo hội tụ

Hai vòng liên tiếp không loại/tách/gộp và độ dịch chuyển tâm lớn nhất ≤0,1 trong demo. Vòng cuối bỏ thao tác cấu trúc không được dùng làm bằng chứng hội tụ. Nếu hết 50 vòng, app vẫn trả ảnh nhưng ghi “Hết số vòng”. Đây là tiêu chí dừng thực dụng, không chứng minh nghiệm toàn cục.

<!-- pagebreak -->
## 4 Vì sao đổi K mà đầu ra giống nhau

Demo cũ giữ `init_k=10` dù bạn kéo K. Với seed cố định, tâm khởi tạo giống nhau. Nếu các giá trị K vẫn dẫn đến cùng quyết định tách/gộp, các tâm và nhãn cuối có thể giống nhau hoàn toàn.

Trên ảnh phong cảnh, Lab, cạnh tối đa 200, init_k=10, θN=60, θS=25, θc=30, L=2, tối đa 50 vòng, seed=0, tôi đã chạy lại bằng pipeline web. Bảng dưới lấy K=3 làm mốc cho MAE và ARI.

| Giá trị | Khởi tạo | Cụm cuối | Vòng | Hội tụ | MAE RGB | ARI |
| --- | --- | --- | --- | --- | --- | --- |
| 3 | 10 | 7 | 20 | Có | 0.00 | 1.0000 |
| 5 | 10 | 7 | 20 | Có | 0.00 | 1.0000 |
| 7 | 10 | 7 | 22 | Có | 0.02 | 0.9991 |
| 9 | 10 | 7 | 22 | Có | 0.02 | 0.9991 |

**K=3 và K=5 giống hệt ở mức pixel.** K=7 và K=9 vẫn có 7 cụm nhưng sai số và ảnh thay đổi rất nhỏ. Vì vậy nhận xét “nhìn giống nhau” của bạn có cơ sở thực nghiệm.

### Ba trường hợp cần phân biệt

- **Giống thật:** MAE RGB=0; có thể cùng nhãn và cùng màu tâm.
- **Nhìn gần giống:** số cụm bằng nhau nhưng nhãn/màu tâm hơi khác; MAE nhỏ, ARI gần 1.
- **Chưa chạy lại:** giao diện đã đổi tham số nhưng còn ảnh cũ. Demo hiện tại ẩn kết quả cũ và yêu cầu bấm Phân cụm ảnh, nên không trộn hai trạng thái.

**MAE RGB** là trung bình trị tuyệt đối chênh lệch màu, đơn vị 0–255. **ARI** so sánh hai phân hoạch, bỏ qua việc đổi tên nhãn. ARI=1 nghĩa hai phân hoạch tương đương; không phải accuracy vì đây là so với lần chạy khác, không phải nhãn chuẩn.

### Cách trả lời thầy

“K trong phiên bản ISODATA của nhóm là số cụm định hướng, còn init_k quyết định số tâm ban đầu. Khi giữ init_k, seed và các ngưỡng, một khoảng K có thể không làm đổi quyết định tách/gộp. Nhóm đã đo được K=3 và 5 cho cùng ảnh. Nhóm bổ sung khảo sát riêng K và khảo sát đồng thời K với init_k để phân biệt hai ảnh hưởng.”

<!-- pagebreak -->
## 5 Tham số đầu vào ảnh hưởng đến ảnh ra sao

| Tham số | Vai trò và xu hướng | Điều cần thận trọng |
|---|---|---|
| K định hướng | Điều khiển nhánh tách/gộp và trường hợp số cụm ít | Không bắt buộc số cụm cuối bằng K; đổi K có thể không đổi ảnh |
| init_k | Số tâm ban đầu; đổi cách chia dữ liệu ban đầu | Không bằng số cụm cuối; nhiều tâm hơn chưa chắc tốt hơn |
| θS ngưỡng tách | Giảm ngưỡng làm điều kiện tách dễ đạt hơn ở cùng trạng thái | K cuối không bảo đảm tăng đơn điệu do còn gộp/loại; có thể dao động |
| θc ngưỡng gộp | Tăng ngưỡng cho phép gộp nhiều cặp tâm hơn | Có thể làm mất vùng màu nhỏ; K cuối không luôn giảm đơn điệu |
| θN hoặc % pixel | Tăng ngưỡng làm cụm nhỏ dễ bị loại; ảnh có thể bớt chi tiết nhỏ | Chi tiết nhỏ không nhất thiết là nhiễu; không xóa pixel mà gán lại |
| L | Số cặp gộp tối đa trong một vòng | L=0 tắt gộp; không đồng nghĩa tắt tách |
| Số vòng tối đa | Cho thuật toán thêm cơ hội ổn định | Nhiều vòng hơn không sửa được mọi dao động do ngưỡng |
| Seed | Điều khiển ngẫu nhiên lúc khởi tạo | Giữ seed để so sánh; nhiều seed để đánh giá độ ổn định |

### Màu vị trí và kích thước

**RGB/Lab/Xám:** thay không gian đặc trưng, thay hình học khoảng cách. Lab ở đây là mã hóa 8-bit OpenCV. Không so SSE trực tiếp giữa RGB và Lab để nói phương pháp nào tốt hơn. Xám bỏ thông tin màu nên hai màu khác nhau nhưng cùng độ sáng có thể nhập lại.

**XY:** thêm tọa độ đã chuẩn hóa về 0–255, nhân trọng số w. Vì khoảng cách bình phương, phần tọa độ đóng góp theo w². Tăng w có thể tạo cụm tập trung theo vị trí hơn, nhưng không bảo đảm liên thông hay đúng vật thể. Khi w=0, vị trí không ảnh hưởng.

**Kích thước xử lý:** tăng kích thước giữ chi tiết hơn nhưng nhiều pixel hơn, chạy lâu và tốn bộ nhớ hơn. Resize thay dữ liệu nên cũng có thể thay cụm. Demo mặc định mới là 200; khi đối chiếu bảng, giữ đúng 200.

**Quy tắc thí nghiệm:** mỗi lần chỉ đổi một yếu tố, giữ ảnh, kích thước, seed và tham số khác. Riêng chế độ K+init_k thay hai yếu tố, phải ghi rõ. Không chọn hàng SSE thấp nhất khi K khác nhau để tuyên bố “tốt nhất”.

<!-- pagebreak -->
## 6 Chọn ảnh phù hợp cho từng câu chuyện

| Ảnh trong app | Nên dùng để nói gì | Không nên suy diễn |
|---|---|---|
| Phong cảnh | K định hướng khác K cuối; nhiều K cho ảnh gần nhau | Cụm không tự mang tên trời, cây, nước |
| Cà phê | Tác động ngưỡng gộp; số vùng màu thay đổi dễ nhìn | Màu nâu có thể thuộc cả gỗ và cà phê |
| Mèo Chelsea | Kết cấu, nhiều màu gần nhau; tác động XY | Chưa phải tách con mèo khỏi nền chính xác |
| Đồng xu | Phân cụm cường độ; K-means cố định K | Một cụm không tương ứng một đồng xu |
| Bốn vùng màu | Dữ liệu tổng hợp biết có 4 vùng; kiểm chứng ổn định | Thành công trên ảnh đơn giản không chứng minh ảnh thật luôn đúng |
| Dải xám và ô nhỏ | Tăng θN làm mất nhóm chi tiết ít pixel | Không gọi mọi chi tiết nhỏ là nhiễu |

### Nguồn ảnh bổ sung

- Cà phê: Rachel Michetti / Pikolo Espresso Bar, CC0 theo tài liệu scikit-image.
- Mèo Chelsea: Stefan van der Walt, CC0 theo tài liệu scikit-image.
- Đồng xu: Brooklyn Museum Collection qua scikit-image, tài liệu ghi “No known copyright restrictions”.
- Hai ảnh kiểm chứng được tạo bằng NumPy của dự án, không phải ảnh thực chụp từ Internet.

Ba file tải về đã kiểm tra SHA256 với registry scikit-image. Nguồn chi tiết ở `images/demo/SOURCES.md`; ảnh đã lưu offline nên hôm báo cáo không cần tải lại. Nguồn 5 ảnh cũ chưa được xác minh trong lần nâng cấp này.

### Các bước dùng app mới

1. Chọn ảnh mẫu hoặc tải PNG/JPG/WEBP; chọn không gian màu.
2. Chọn K. Bật “Khởi tạo bằng K” nếu muốn số tâm đầu bằng K; tắt để nhập init_k riêng.
3. Mở nâng cao, đặt các ngưỡng, kích thước và seed; bấm Phân cụm ảnh.
4. Đọc dòng “K định hướng → Tâm ban đầu → Cụm cuối”, không chỉ nhìn ảnh.
5. Chọn Khảo sát tham số, chọn yếu tố, bấm Chạy 4 cấu hình.
6. Đọc MAE/ARI và trạng thái hội tụ; tải ZIP để lưu ảnh, cấu hình và sự kiện.

<!-- pagebreak -->
## 7 Demo A giải thích K trong khoảng một phút

**Thiết lập:** ảnh Phong cảnh; Lab; K=5; tắt Khởi tạo bằng K; số tâm đầu=10; θS=25; θc=30; cụm tối thiểu=0,2%; L=2; vòng=50; cạnh=200; XY tắt; seed=0. Bấm Phân cụm ảnh.

Chọn Khảo sát tham số → “K định hướng (giữ số tâm ban đầu)” → Chạy 4 cấu hình. K sẽ nhận 3,5,7,9 nhưng init_k vẫn là 10. Hãy chỉ vào số cụm cuối cùng bằng 7, rồi chỉ MAE=0 của K=5 so với K=3.

**Lời nói:** “Đây là cùng một dữ liệu và khởi tạo. Thay K chưa đủ làm đổi kết quả. Khi các điều kiện tách/gộp không đổi, thuật toán có thể trả cùng phân hoạch. Nhóm không chỉnh màu đầu ra để làm nó trông khác.”

Sau đó chuyển sang “K và số tâm ban đầu cùng thay đổi”.

| Giá trị | Khởi tạo | Cụm cuối | Vòng | Hội tụ | MAE RGB | ARI |
| --- | --- | --- | --- | --- | --- | --- |
| 2 | 2 | 4 | 22 | Có | 0.00 | 1.0000 |
| 4 | 4 | 5 | 20 | Có | 16.37 | 0.6142 |
| 8 | 8 | 7 | 19 | Có | 18.02 | 0.5474 |
| 12 | 12 | 8 | 22 | Có | 18.93 | 0.5173 |

**Lời nói:** “Lần này K và init_k cùng đổi 2,4,8,12, số cụm cuối quan sát được là 4,5,7,8. Đây là tác động phối hợp hai tham số, không được gọi là tác động riêng của K.”

Nếu thầy muốn số cụm đúng theo yêu cầu, chọn “K-means với K cố định” để minh họa thuật toán đối chứng. Không đổi ISODATA thành ép K rồi vẫn gọi kết quả đó là hành vi tự điều chỉnh số cụm.

### Kiểm chứng bổ sung

Ảnh “Bốn vùng màu · kiểm chứng”, RGB; K=5; init_k=10; các ngưỡng cơ sở. Khảo sát K giữ init_k cho kết quả 4 cụm ở cả 3,5,7,9 và ảnh đầu ra giống hệt nhau trong lần chạy này. Đây là ví dụ kết quả ổn định phù hợp với cấu trúc ảnh biết trước.

**Dự phòng offline:** mở `landscape_k.zip`, `landscape_linked.zip` hoặc hình PNG cùng tên trong thư mục kết quả; cấu hình và bảng nằm trong JSON đi kèm.

<!-- pagebreak -->
## 8 Demo B ngưỡng gộp thay đổi vùng màu

**Thiết lập:** ảnh Cà phê; Lab; K=5; init_k=10 giữ riêng; θS=25; θc=30; cụm tối thiểu=0,2%; L=2; vòng=50; cạnh=200; XY tắt; seed=0. Bấm Phân cụm ảnh rồi khảo sát “Ngưỡng gộp θc”.

| Giá trị | Khởi tạo | Cụm cuối | Vòng | Hội tụ | MAE RGB | ARI |
| --- | --- | --- | --- | --- | --- | --- |
| 10 | 10 | 10 | 42 | Có | 0.00 | 1.0000 |
| 25 | 10 | 8 | 15 | Có | 7.84 | 0.6245 |
| 45 | 10 | 4 | 21 | Có | 14.44 | 0.4619 |
| 70 | 10 | 4 | 50 | Không | 13.96 | 0.4826 |

![Kết quả khảo sát](../results/report_20261120/coffee_merge.png)

**Cách giải thích:** tăng θc mở rộng điều kiện để hai tâm được xem là gần nhau. Trên ảnh này, giá trị 10,25,45 cho 10,8,4 cụm. Tuy nhiên θc=70 chưa hội tụ sau 50 vòng; không chọn nó chỉ vì số cụm ít. Không lấy quan sát này làm định lý cho mọi ảnh.

**Câu thầy có thể hỏi:** “SSE tăng thì có xấu hơn không?” Trả lời: khi gộp bớt cụm, khả năng biểu diễn màu chi tiết giảm nên SSE có thể tăng; cần cân nhắc số cụm và mục tiêu. Chưa có nhãn chuẩn để kết luận độ đúng đối tượng.

<!-- pagebreak -->
## 9 Demo C ngưỡng tách và chi tiết nhỏ

### Khảo sát ngưỡng tách trên ảnh cà phê

Giữ cấu hình cơ sở ở demo B, chọn “Ngưỡng tách θS”.

| Giá trị | Khởi tạo | Cụm cuối | Vòng | Hội tụ | MAE RGB | ARI |
| --- | --- | --- | --- | --- | --- | --- |
| 10 | 10 | 8 | 50 | Không | 0.00 | 1.0000 |
| 20 | 10 | 7 | 16 | Có | 2.02 | 0.9176 |
| 35 | 10 | 7 | 16 | Có | 2.02 | 0.9176 |
| 60 | 10 | 7 | 16 | Có | 2.02 | 0.9176 |

**Nhận xét:** θS=10 cho 8 cụm nhưng chưa hội tụ trong 50 vòng; θS=20,35,60 đều cho 7 cụm trong 16 vòng. Tăng/giảm ngưỡng không bảo đảm ảnh đổi liên tục. Ngưỡng chỉ có tác dụng khi các thống kê vượt qua điều kiện tương ứng.

### Khảo sát loại cụm nhỏ trên ảnh kiểm chứng

Chọn “Dải xám + ô nhỏ · kiểm chứng”; Xám; K=7; init_k=7; θS=80; θc=0; cạnh=200; seed=0; vòng=50; XY tắt. Các thiết lập này hạn chế tách/gộp để dễ quan sát việc loại nhóm ít điểm. Chạy ảnh, chọn “Cụm tối thiểu (% pixel)”.

| Giá trị | Khởi tạo | Cụm cuối | Vòng | Hội tụ | MAE RGB | ARI |
| --- | --- | --- | --- | --- | --- | --- |
| 0.05 | 7 | 7 | 3 | Có | 0.00 | 1.0000 |
| 0.2 | 7 | 7 | 3 | Có | 0.00 | 1.0000 |
| 1 | 7 | 6 | 3 | Có | 0.22 | 0.9940 |
| 3 | 7 | 6 | 3 | Có | 0.22 | 0.9940 |

Nhìn vào ô sáng nhỏ ở góc trái phía trên: khi tăng tỷ lệ tối thiểu, cụm ít điểm có thể bị loại và ô này nhận màu của cụm còn lại. Phần trăm được đổi sang số pixel thực tế; phải đọc θN trong cấu hình xuất ra. Biên resize có thể tạo thêm mức xám, nên không đoán cứng số cụm chỉ từ số dải gốc.

**Lời nói:** “Loại cụm nhỏ không có nghĩa xóa pixel. Chi tiết ít điểm được gán vào nhóm khác; nếu đó là đối tượng nhỏ cần giữ thì ngưỡng cao có thể gây mất thông tin.”

Nếu thời gian ngắn, chỉ chọn demo A và B; demo C dùng khi thầy hỏi sâu hơn.

<!-- pagebreak -->
## 10 Demo D ảnh xám vị trí và đọc chỉ số

### K-means cố định K trên đồng xu

Chọn ảnh Đồng xu, Xám, cạnh=200, seed=0, XY tắt, vòng=50. Sau khi chạy ISODATA, chọn khảo sát “K-means với K cố định”. Các lần chạy dùng K=2,4,8,12, một khởi tạo và cùng giới hạn vòng.

| Giá trị | Khởi tạo | Cụm cuối | Vòng | Hội tụ | MAE RGB | ARI |
| --- | --- | --- | --- | --- | --- | --- |
| 2 | 2 | 2 | 7 | — | 0.00 | 1.0000 |
| 4 | 4 | 4 | 13 | — | 21.51 | 0.4891 |
| 8 | 8 | 8 | 11 | — | 20.32 | 0.2607 |
| 12 | 12 | 12 | 15 | — | 20.96 | 0.1819 |

**Thông điệp:** K-means có số tâm yêu cầu cố định, nhưng một nhóm mức xám có thể chứa nhiều đồng xu và cả nền. Không dùng K=12 để kết luận đã nhận diện 12 đồng xu. Cột hội tụ để trống vì hàm K-means hiện không trả cờ hội tụ.

### XY trên ảnh mèo

Chọn Mèo Chelsea, Lab, K=5, init_k=10 giữ riêng, ngưỡng cơ sở và cạnh=200. Chọn khảo sát “Trọng số vị trí XY”.

| Giá trị | Khởi tạo | Cụm cuối | Vòng | Hội tụ | MAE RGB | ARI |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | 10 | 4 | 19 | Có | 0.00 | 1.0000 |
| 0.15 | 10 | 4 | 23 | Có | 1.95 | 0.8925 |
| 0.4 | 10 | 10 | 44 | Có | 14.66 | 0.1510 |
| 0.8 | 10 | 10 | 34 | Có | 19.39 | 0.0572 |

Khi tăng trọng số vị trí, các pixel cùng màu nhưng ở xa nhau chịu khoảng cách lớn hơn, có thể bị chia thành nhóm khác. Những mảng chia theo vị trí không tự động là đối tượng. Không so SSE giữa các trọng số XY để xếp hạng vì chính không gian khoảng cách đã đổi.

### Các chỉ số cần đọc đúng

- Số tâm và số cụm có pixel: có thể khác nhau ở dữ liệu suy biến; app hiển thị cả hai trong khảo sát.
- SSE cuối: tính theo nhãn và tâm trả về, khác thời điểm SSE lịch sử trước tách/gộp.
- MAE RGB và tỷ lệ pixel khác: đo chênh lệch ảnh tái tạo với ca đầu tiên; không đo độ đúng đối tượng.
- ARI với ca đầu: so phân hoạch không phụ thuộc tên nhãn; không có nhãn chuẩn.
- Thời gian: đo lần tính thuật toán; lần lấy lại cache không phải phép đo mới. Các máy khác nhau có thể cho thời gian khác nhau.

<!-- pagebreak -->
## 11 Bài nói báo cáo khoảng tám phút

### Mở đầu khoảng 40 giây

“Đề tài nhóm em là phân cụm ảnh bằng ISODATA. Mỗi pixel được biểu diễn bằng màu và tùy chọn vị trí. Nhóm đã cài đặt thuật toán bằng NumPy, xây dựng K-means đối chứng và giao diện web để quan sát sự thay đổi số cụm. Kết quả hiện là phân cụm pixel, chưa gán tên đối tượng.”

### Giải thích thuật toán khoảng 90 giây

“Thuật toán bắt đầu bằng các tâm. Mỗi pixel vào tâm gần nhất, sau đó tâm được cập nhật bằng trung bình. Nhóm nhỏ có thể bị loại; nhóm phân tán có thể được tách theo chiều độ lệch chuẩn lớn nhất; hai tâm gần nhau có thể được gộp bằng trung bình có trọng số. Thống kê ảnh hưởng đến tâm ở vòng sau, rồi tâm lại quyết định nhãn mới.”

Đưa một công thức trung bình và một công thức SSE. Nếu thầy hỏi mối liên kết, giải thích trung bình là nghiệm tối thiểu SSE khi nhãn cố định, sigma là cách phân rã độ lệch theo từng chiều để chọn hướng tách.

### Phần đã thực hiện khoảng 60 giây

“Nhóm có kiểm thử cơ chế tách, gộp, loại trên dữ liệu 2D; kiểm tra SSE cuối và dữ liệu không hợp lệ; thực nghiệm ảnh thật; bổ sung khảo sát từng tham số. Giao diện lưu cấu hình cùng kết quả, phân biệt hội tụ với hết số vòng.”

### Demo khoảng ba phút

Chạy demo A trong khoảng một phút, demo B khoảng một phút. Thời gian còn lại mở biểu đồ và tải ZIP. Chỉ thực hiện demo C/D khi cần hoặc còn thời gian. Không chạy ngẫu nhiên nhiều tham số cùng lúc trước thầy.

### Phân tích và hạn chế khoảng 60 giây

“K chỉ định hướng nên nhiều K có thể cho cùng ảnh. Trên một ảnh, ngưỡng gộp thể hiện tác động rõ; nhưng một số cấu hình chưa hội tụ. Các kết quả demo mới chỉ một seed, chưa suy rộng. SSE giảm không chứng minh phân đoạn đúng đối tượng, đặc biệt khi số cụm hoặc đặc trưng khác nhau.”

### Kế hoạch khoảng 30 giây

“Tiếp theo nhóm mở rộng khảo sát nhiều seed, đánh giá ảnh hưởng tương tác tham số, bổ sung nhãn chuẩn nếu mục tiêu là đánh giá phân đoạn đối tượng, và hoàn thiện tài liệu nguồn ảnh.”

Nếu thầy ngắt lời, trả lời câu hỏi đang hỏi trước, rồi quay về hình hoặc công thức liên quan; không tiếp tục đọc bài nói như kịch bản cố định.

<!-- pagebreak -->
## 12 Vấn đáp về thuật toán và công thức

**1 ISODATA khác K-means ở đâu?** K-means giữ số tâm cố định. ISODATA thêm loại/tách/gộp để số cụm thay đổi theo thống kê và ngưỡng. Lợi ích là linh hoạt hơn; đánh đổi là nhiều tham số, có thể chậm hoặc dao động.

**2 Có tự tìm số cụm tối ưu không?** Không có bảo đảm như vậy trong code này. Nó tự điều chỉnh theo quy tắc, phụ thuộc dữ liệu, khởi tạo và ngưỡng. Không gọi K cuối là số vật thể thực.

**3 Vì sao cập nhật bằng trung bình?** Với nhóm điểm cố định, trung bình làm tổng bình phương khoảng cách đến tâm nhỏ nhất. Đây là mối nối giữa công thức tâm và SSE.

**4 Vì sao không dùng trung bình khoảng cách để thay sigma?** Dⱼ là một số mô tả bán kính trung bình; sigma là vector theo các chiều, giúp chọn chiều tách. Hai đại lượng không tương đương.

**5 Vì sao gộp có trọng số?** Tâm chung phải là trung bình của tất cả điểm. Nếu nhóm có 2 điểm và nhóm có 100 điểm, không thể cho hai tâm trọng lượng ngang nhau.

**6 Tách có tạo ngay hai nhóm pixel không?** Hàm tách tạo hai tâm đề xuất. Vòng kế tiếp mới gán pixel theo tâm mới rồi cập nhật trung bình.

**7 Điều kiện tách có phải chỉ sigma>θS không?** Không. Còn điều kiện số điểm và Dⱼ lớn hơn D trung bình, hoặc nhánh tổng số cụm quá ít; code luôn yêu cầu ít nhất hai điểm.

**8 Tại sao chọn chiều sigma lớn nhất?** Đây là hướng phân tán lớn nhất trong các trục đặc trưng đang dùng. Bản cài đặt không tìm hướng riêng bằng PCA.

**9 Tại sao gộp rồi lại tách?** Các ngưỡng có thể đưa ra yêu cầu ngược nhau; tâm và nhãn thay đổi qua các vòng. Max_iter giới hạn thời gian; không có bảo đảm mọi cấu hình đều hội tụ.

**10 Có thể tắt tách/gộp để kiểm tra không?** Trong test 2D, ngưỡng tách rất lớn và θc=0 làm hai cơ chế không kích hoạt; chọn θN nhỏ và cùng khởi tạo để đối chiếu với K-means. Không áp dụng kết luận tương đương nếu cụm rỗng/nhỏ vẫn bị xử lý khác.

**11 Độ phức tạp?** Bước gán khoảng O(N×N_c×d) mỗi vòng; bộ nhớ ma trận khoảng cách O(N×N_c). Gộp có phần khoảng cách các tâm O(N_c²×d) và sắp xếp cặp. N_c thay đổi nên không chỉ nhìn số vòng để đo tốc độ.

<!-- pagebreak -->
## 13 Vấn đáp về thực nghiệm và demo

**12 Đổi K không đổi ảnh có phải app lỗi?** Kiểm tra đã bấm chạy lại, K₀ và seed có đổi không. Trong kết quả đã kiểm chứng, K=3/5 thực sự trùng ảnh khi init_k=10. Cache dùng toàn bộ cấu hình làm khóa; app còn ẩn kết quả khi cấu hình thay đổi.

**13 Vì sao bật Khởi tạo bằng K dễ thấy khác?** Vì lúc đó đổi cả K lẫn init_k, làm thay khởi tạo. Đó là tác động phối hợp, không được diễn giải thành tác động riêng của K.

**14 Tham số 25 và 30 có tối ưu không?** Đây là cấu hình cơ sở để thí nghiệm, chưa chứng minh tối ưu. Nhóm đã so sánh các giá trị trong khảo sát và ghi cả lần không hội tụ.

**15 Ít cụm hơn có tốt hơn không?** Không tuyệt đối. Nó đơn giản hóa màu nhưng có thể gộp mất chi tiết quan trọng. Phải xét mục tiêu, hình ảnh và tiêu chí phù hợp.

**16 Tại sao dùng Lab?** Để khảo sát một cách biểu diễn màu khác RGB. Code dùng Lab 8-bit OpenCV; không tuyên bố Euclid trên mã hóa này bằng mọi định nghĩa Delta E hay Lab luôn tốt hơn.

**17 Tại sao SSE không so được khi thêm XY?** Hàm khoảng cách đã thêm các chiều vị trí và trọng số. Số đo phản ánh mục tiêu khác; không còn cùng thang để xếp hạng trực tiếp.

**18 ARI=1 nghĩa chính xác 100% không?** Không. Trong app, một lần chạy được so với lần khác; ARI=1 chỉ nói phân hoạch tương đương dù đổi tên nhãn. Cần nhãn chuẩn nếu muốn đánh giá độ đúng so với mục tiêu thực.

**19 Vì sao số liệu trên web khác bảng cũ?** Web dùng Pillow/Lanczos, áp dụng EXIF và nền trắng cho ảnh trong suốt; CLI cũ dùng OpenCV/INTER_AREA. Kích thước và tham số cũng phải giống nhau. Dùng JSON của đúng lần chạy khi trình bày.

**20 Làm sao chứng minh test có ý nghĩa?** Test kiểm tra từng cơ chế bằng dữ liệu đã biết, SSE trực tiếp từ nhãn/tâm, bất biến khi đổi tên nhãn và tính đúng của tham số khảo sát. Test đạt không chứng minh đúng mọi ảnh; cần thực nghiệm rộng hơn.

**21 Nhóm đã nhận diện bệnh trong ảnh X-quang chưa?** Chưa. Đó chỉ là minh họa phân cụm cường độ, không có nhãn bệnh hoặc đánh giá chẩn đoán. Không dùng làm minh chứng y khoa.

**22 Nếu thầy hỏi điều chưa kiểm chứng?** Trả lời: “Phần đó nhóm chưa đủ bằng chứng để kết luận. Nhóm sẽ giữ các yếu tố còn lại cố định và kiểm tra theo thí nghiệm …”. Nêu cách kiểm tra cụ thể, không đoán một kết luận cho xong.

<!-- pagebreak -->
## 14 Phân công kiểm tra và dự phòng

### Phân công tối nay

**Bạn, trưởng nhóm:** chốt bài nói; giải ví dụ bốn điểm không nhìn tài liệu; tự chạy demo A/B; duyệt các câu kết luận và những điều chưa làm. Không chỉ học thuộc tên tham số.

**Thành viên 2:** chạy test và đối chiếu công thức–hàm; hỏi bạn về AND/OR khi tách, trọng số khi gộp, hội tụ và SSE. Bàn giao log thật và các điểm còn chưa rõ.

**Thành viên 3:** kiểm tra file ảnh và nguồn; mở bộ ZIP/PNG offline; kiểm tra bảng đúng cấu hình; hỗ trợ phần hình và hỏi bạn về kết quả. Phân công này là kế hoạch, không tự nhận thành tích ai đã thực hiện trước đây.

### Danh sách trước buổi báo cáo

- Chạy từ thư mục gốc: `venv/Scripts/python.exe -m streamlit run streamlit_app.py`.
- Mở localhost:8501; kiểm tra upload một ảnh thật và tải PNG/ZIP về được.
- Giữ cửa sổ terminal; không đóng nó trong lúc demo.
- Đặt cạnh xử lý 200, seed=0 và tham số theo đúng kịch bản.
- Phóng to trình duyệt vừa đủ để thầy thấy K, init_k, số cụm cuối và ảnh.
- Mở sẵn thư mục kết quả và PDF offline; giữ bản dự phòng trên USB hoặc máy thứ hai.
- Tập khoảng 8 phút và dành thời gian trả lời; không cố trình diễn tất cả tính năng.

### Khi gặp trục trặc

**Ảnh không khác:** đọc ba loại K, kiểm tra nút chạy, xem MAE/ARI. Nếu thật sự giống thì dùng nó để giải thích đúng bản chất, không đổi ngẫu nhiên mọi tham số.

**Chạy lâu:** giảm cạnh về 160 hoặc 200, tắt so sánh K-means khi không cần. Số liệu mới là cấu hình mới, không trộn bảng cũ.

**Hết vòng:** ghi nhận trung thực, mở nhật ký xem tách/gộp; tăng vòng là một thí nghiệm khác, không đảm bảo chữa hết dao động.

**Web không mở:** chạy lại lệnh trong terminal; nếu vẫn lỗi, dùng PNG/ZIP đã lưu. Kết quả offline có cấu hình nên vẫn báo cáo được tiến độ.

### Tài liệu nguồn chính

[1] CATALYST ISOCLUS: https://catalyst.earth/catalyst-system-files/professional-help/references/pciFunction_r/easi/E_isoclus.html

[2] scikit-image data: https://scikit-image.org/docs/stable/api/skimage.data.html

[3] Mã nguồn của dự án: core/isodata.py, core/kmeans.py, demo/demo_backend.py, demo/demo_study.py; bằng chứng: results/report_20261120/evidence.json. Nguồn và số liệu được kiểm tra ngày 19/11/2026; công thức mô tả biến thể cài đặt hiện tại.
