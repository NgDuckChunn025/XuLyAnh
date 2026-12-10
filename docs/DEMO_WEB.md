# ISODATA Studio — hướng dẫn demo web

## Đọc mô phỏng trước–sau (29/11)

Ảnh tô sáng nhánh chỉ phục vụ phân tích sâu, không cần bật khi trình bày luồng chính. Mở **Lịch sử bước và phân tích nhánh cụm**, bật **Phân tích sâu: tô sáng nhánh cụm** nếu cần tìm vị trí pixel của một nhánh. Ảnh này giữ màu gốc trong nhánh, giảm sáng phần còn lại còn 15%; không phải ảnh khởi tạo hay ảnh phân cụm đầy đủ.

| Bước | Quan sát gì? | Vì sao ảnh có thể chưa đổi? |
|---|---|---|
| Khởi tạo | Các ô màu tâm được chọn từ dữ liệu | Chưa gán pixel nên chưa có ảnh phân cụm |
| Gán cụm | Ảnh trước–sau, vùng đổi màu; tâm giữ nguyên | Pixel có thể vẫn gần tâm cũ nhất |
| Loại cụm nhỏ | Số tâm giảm, bảng đối chiếu, ảnh sau gán lại | Nếu không có cụm nhỏ thì không đổi |
| Cập nhật tâm | Màu tâm và ảnh đổi; nhãn giữ nguyên | Khi tâm đã gần ổn định, thay đổi rất nhỏ hoặc bị làm tròn khi hiển thị |
| Tách/gộp | Bảng màu tâm trước–sau và điều kiện xét | Chưa gán lại; bấm Tiến để thấy tác động trên ảnh |
| Kết quả cuối | Ảnh gán cuối và thông báo hội tụ/hết vòng | Trạng thái ổn định có thể giống bước trước |

**Pixel đổi màu hiển thị** so sánh RGB của hai ảnh kết quả, không so trực tiếp số nhãn. Đổi số thứ tự cụm không làm tăng chỉ số nếu ảnh vẫn giống. Ngược lại, cập nhật tâm có thể làm đổi màu mà không đổi nhãn. Bật **Đánh dấu vị trí đổi màu** để xem các vị trí đó bằng màu hồng.

Sau bước tách/gộp không có nhãn, ảnh “Trước” ở lần gán kế tiếp là trạng thái có nhãn gần nhất trước đó; giao diện ghi rõ mốc này. Ở lần gán đầu, ảnh bên trái là ảnh đầu vào, chưa tính tỷ lệ thay đổi giữa hai kết quả. Không giả lập thêm một bước gán chỉ để làm ảnh chuyển động.

Demo nhanh: mở bài mẫu tách → Khởi tạo (xem màu tâm) → Gán (xem ảnh đầu tiên) → Loại nhỏ → Cập nhật (xem màu thay đổi) → Xét tách (xem hai tâm mới) → Gán (xem vùng được chia lại). Nếu không xảy ra tách/gộp, dùng bảng điều kiện để giải thích, không coi ảnh giữ nguyên là lỗi.

## Nâng cấp ngày 24/11/2026: demo có bằng chứng

### Theo dõi quá trình

Trong **Mô phỏng từng bước → Diễn biến và theo dõi cụm**, biểu đồ số tâm ghi tất cả bước đã thực hiện. Biểu đồ SSE/pixel chỉ có điểm ở bước có nhãn thật, không tự chạy bước gán để lấp khoảng trống sau tách/gộp. Chọn **Xem lại bước đã thực hiện** để trở về trạng thái tương ứng mà không chạy lại thuật toán.

Chọn **Theo dõi từ tâm khởi tạo**: bảng hiển thị ID xuyên suốt và các tâm kế thừa; ảnh làm sáng pixel thuộc nhánh đang xem. Tâm không đổi cấu trúc giữ ID, hai tâm tách nhận ID mới, tâm gộp nhận ID mới và mang cả hai nguồn. Đây là quan hệ tâm, không phải cam kết rằng cùng tập pixel luôn đi theo một nhánh. Nhánh bị loại không có tâm kế thừa; pixel của nó vẫn được gán sang cụm khác. Tải CSV để giữ các mốc số tâm, SSE và sự kiện.

### Thí nghiệm nhiều seed

Vào **Histogram & tập ảnh → Thí nghiệm nhiều seed và ảnh kiểm chứng**:

1. Chọn ảnh đang dùng hoặc một trong bốn ảnh kiểm chứng. Ảnh kiểm chứng là 160×160; ảnh đang dùng giữ độ phân giải đã chọn ở sidebar.
2. Chọn **Cùng số tâm cuối** để so sánh hai phương pháp ở cùng K trên từng seed. K có thể thay đổi giữa các seed nếu ISODATA cho số tâm khác nhau.
3. Hoặc chọn **Cùng số tâm ban đầu** để kiểm tra khả năng tự điều chỉnh của ISODATA. Cùng k-means++ và seed nên có cùng khởi tạo, nhưng sau đó số tâm có thể khác nhau; SSE thấp hơn khi dùng nhiều tâm hơn không tự chứng minh tốt hơn.
4. Chạy 3, 5 hoặc 10 seed liên tiếp. Bảng báo trung bình và độ lệch chuẩn mẫu; biểu đồ cho thấy sai số từng seed. ARI so seed đầu loại dòng tự so sánh để tránh làm đẹp điểm ổn định.
5. Đọc ARI nhãn chuẩn khi có, kiểm tra cảnh báo chạm giới hạn vòng, rồi tải CSV chứa toàn bộ kết quả và cấu hình.

Thời gian chỉ đo lõi thuật toán, không tính vẽ ảnh và ARI; vẫn phụ thuộc tải máy. ISODATA dùng tol=0,1 và hai vòng yên tĩnh, K-means dùng tol=0,0001 với cách đo dịch tâm khác nhau. Vì thế không coi số vòng là đơn vị chi phí ngang nhau. K-means chạy một khởi tạo mỗi seed, không phải bản tối ưu nhiều khởi tạo chọn kết quả tốt nhất.

### Bộ tình huống và kết quả đã chạy

Đã chạy 4 ảnh × 2 chế độ × 5 seed × 2 phương pháp = **80 dòng kết quả** tại `results/upgrade_20261124/trials.csv`; bảng trung bình/ĐLC ở `summary.csv`. Tái tạo bằng `python -m scripts.build_upgrade_evidence`. Cấu hình RGB, không XY, K=4, init_k=4, θN=51, θS=25, θc=30, L=2, tối đa 30 vòng; ảnh 160×160. Đây là kiểm chứng trên ảnh tổng hợp, chưa phải kết luận cho mọi ảnh tự nhiên.

| Tình huống | Quan sát ở chế độ cùng số tâm ban đầu | Cách giải thích |
|---|---|---|
| Bốn vùng màu | Cả hai ARI=1, SSE/pixel=0 | Bài kiểm tra đơn giản; chưa phân biệt ưu thế |
| Bốn vùng có nhiễu | ISODATA trung bình 7,2 tâm, ARI≈0,722; K-means 4 tâm, ARI≈0,998 | ISODATA tách thêm do phân tán. SSE/pixel thấp hơn (≈1473 so ≈1780) nhưng khôi phục bốn vùng chuẩn kém hơn |
| Vùng nhỏ | ISODATA giữ 2 tâm; K-means giữ 4 tâm nhưng chỉ 2 cụm có pixel; cả hai ARI=1 | Phân biệt số tâm với số cụm có pixel. Thử tăng ngưỡng tối thiểu vượt diện tích vùng nhỏ để quan sát nguy cơ mất vùng |
| Chuyển màu liên tục | Cả hai trung bình SSE/pixel≈419,73 ở cấu hình đã thử | Không đặt nhãn chuẩn tùy tiện; số vùng không có đáp án duy nhất |

Ở ảnh nhiễu, nếu đổi sang cùng số tâm cuối, K-means cũng trung bình 7,2 tâm và ARI≈0,732. Điều này giúp giải thích tác động của **số cụm** tới tiêu chí, tránh kết luận từ hai phép so sánh khác nhau.

### Kịch bản trình bày khoảng 3 phút

- **40 giây:** mở bài mẫu tách; khởi tạo, gán, cập nhật. Chỉ ra tâm là trung bình và màu ảnh thay đổi theo tâm.
- **50 giây:** tiến đến tách, chỉ ID cha và hai ID con. Tiến thêm để thấy vùng pixel mới; dùng biểu đồ số tâm và chọn bước cũ để đối chiếu.
- **60 giây:** mở ảnh có nhiễu, chạy nhiều seed (nên chạy sẵn trước giờ báo cáo). Giải thích một trường hợp SSE thấp hơn nhưng ARI nhãn chuẩn thấp hơn: giữ màu và đúng vùng là hai tiêu chí khác nhau.
- **30 giây:** kết luận có điều kiện: biết K và ưu tiên ổn định vùng thì xem K-means; chưa rõ số cụm thì khảo sát ISODATA nhưng phải điều chỉnh ngưỡng và kiểm tra vùng nhỏ/nhiễu. Kết luận dựa trên bảng đo, không dựa tên thuật toán.

Tối ưu đã áp dụng: lưu đặc trưng mô phỏng trong cache giới hạn bốn cấu hình; thống kê SSE và quan hệ tâm chỉ tính một lần mỗi trạng thái; các bước có nhãn giống nhau chia sẻ mảng nhãn; thử nghiệm chỉ chạy khi bấm nút, đổi widget không chạy lại và không hiển thị kết quả cũ cho cấu hình mới.

## Đọc bảng tâm khi mô phỏng

Ảnh nguồn trong mô phỏng được đọc riêng ở tối đa 1200 pixel. Ảnh kết quả giữ đúng kích thước tính toán, không kéo ảnh 200 pixel lên đầy khung. Muốn thêm chi tiết thật, chọn cạnh xử lý 640 hoặc 800 rồi khởi tạo lại. Phân cụm thay màu pixel bằng màu tâm nên vẫn mất sắc độ; đây là tính chất của kết quả, không phải lỗi làm mờ.

Các cột Lab là **tọa độ màu tâm**, không phải tham số người dùng điều chỉnh. Theo mã hóa OpenCV 8-bit: L từ 0 tối đến 255 sáng; a dưới 128 thiên xanh lá, trên 128 thiên đỏ; b dưới 128 thiên xanh lam, trên 128 thiên vàng. Đổi về CIELAB: L*=L×100/255, a*=a−128, b*=b−128. L trong bảng khác L = số cặp gộp tối đa.

- **Gán cụm:** tâm giữ nguyên, nhãn pixel thay đổi.
- **Cập nhật:** mỗi tọa độ tâm bằng trung bình tọa độ của pixel thuộc cụm; có thể tăng hoặc giảm.
- **Tách:** tâm được dịch ±0,5σ trên chiều phân tán lớn nhất khi đủ điều kiện.
- **Gộp:** tâm mới bằng (n₁μ₁+n₂μ₂)/(n₁+n₂).
- **Loại/tách/gộp:** số thứ tự hàng có thể đổi. Bảng đối chiếu tâm trước–sau cho biết quan hệ thật; không so hai hàng cùng số rồi mặc định đó là cùng cụm.

Nhấp tiêu đề cột chỉ sắp xếp bảng hiển thị. Nút Tiến thực hiện thao tác tiếp theo; nút Lùi xem trạng thái đã lưu. Cùng ảnh, tham số và seed sẽ tái hiện cùng quá trình. Có thể mở bảng chênh lệch ở bước cập nhật để giải thích từng tọa độ tăng/giảm.

Nguồn quy ước: [OpenCV – chuyển đổi màu Lab](https://docs.opencv.org/4.10.0/de/d25/imgproc_color_conversions.html).

## Đúng trọng tâm và đúng độ phân giải đầu vào

Mặc định mới là **640 pixel cho đầu vào thuật toán**, có thể chọn đến 800 ở mục riêng **Độ phân giải đầu vào**. Đây là chạy gán/cập nhật/tách/gộp trên số pixel lớn hơn, không phải lấy ảnh 200 pixel phóng lên. Ảnh nguồn nhỏ giữ kích thước thật. File phong cảnh gốc 4608×3456; bản xem bên trái đọc từ nguồn ở tối đa 1200, có ghi rõ đây là bản xem. Mở **Xem đúng ảnh đưa vào thuật toán** để kiểm tra dữ liệu dùng tính chỉ số. Các bài mô phỏng tách/gộp vẫn chủ động chọn 200 để chạy nhanh.

Trong **Histogram & tập ảnh**, phần **Kết luận theo tiêu chí** có bảy phương diện: giữ đặc trưng, giữ màu, thời gian, điều chỉnh số cụm, chi tiết ít pixel, ổn định và đúng đối tượng. Mỗi tiêu chí tách số liệu quan sát được khỏi điều chưa chứng minh được. Chọn mục tiêu để nhận khuyến nghị có điều kiện, tải bảng nhận xét CSV để đưa vào báo cáo.

### Dàn ý kết luận với thầy

1. Gán/cập nhật: chứng minh pixel nhận nhãn gần nhất và tâm mới là trung bình bằng ví dụ trong app.
2. Tách/gộp: dừng ở bảng điều kiện, chỉ rõ số cụm trước–sau và nhãn đổi sau gán lại.
3. Histogram: chỉ kênh, khoảng giá trị, số pixel, trung bình và độ lệch chuẩn; đối chiếu vùng pixel. Phân bố rộng hỗ trợ lý giải tách, nhưng không tự đủ điều kiện tách.
4. So sánh trên cùng ảnh và đặc trưng: ghi K, khởi tạo, giới hạn vòng, số pixel; chọn trước mục tiêu đánh giá.
5. Kết luận ưu điểm và hạn chế theo mục tiêu. ISODATA linh hoạt số cụm nhưng nhiều ngưỡng và nguy cơ mất chi tiết nhỏ; K-means dễ kiểm soát K nhưng phải chọn K và vẫn nhạy khởi tạo. Chỉ số thấp hơn chỉ là ưu thế theo chỉ số đó.
6. Không kết luận về đúng đối tượng khi chưa có nhãn chuẩn, hoặc về ổn định từ một seed. Nếu phương pháp chạm giới hạn vòng, cần kiểm tra thêm trước khi khái quát.

Bằng chứng mới theo đầu vào cạnh tối đa 640, K=5/init=5, seed=0: [5 cặp thực nghiệm](../results/comparison_20261123_640/RESULTS.md). Khác bảng cũ cả độ phân giải và khởi tạo; không so hai bảng để kết luận riêng tác động của độ phân giải. Đặc biệt K-means trên ảnh bốn vùng chạy đủ 50 vòng và sai số lớn với một khởi tạo này; cần nhiều seed/khởi tạo để kiểm chứng, không dùng làm minh chứng K-means luôn kém.

## Bản cập nhật 23/11: bài trình diễn và ảnh rõ hơn

Trang mở đầu chia ba mục tiêu: hiểu cơ chế → đọc phân bố → kiểm chứng. Mục **Bắt đầu bài trình diễn** có hai nút đặt sẵn cấu hình tách/gộp trên ảnh bốn vùng màu. Sau khi chọn bài, bấm Khởi tạo rồi Tiến một bước. Đây là cấu hình minh họa cơ chế đã kiểm chứng, không phải tham số tối ưu cho ảnh thực.

### Vì sao ảnh trước đây mờ?

Ảnh được thu xuống cạnh 200 pixel để chạy nhanh rồi kéo rộng trên màn hình. Thu nhỏ làm mất chi tiết; phân cụm cũng thay nhiều sắc độ bằng màu tâm. Phóng to hoặc làm nét không thể khôi phục thông tin vốn không có trong file.

- **Chất lượng hiển thị → Giữ rõ pixel:** phóng theo nearest-neighbor nguyên lần và xuất PNG, không thêm màu vào mảng hiển thị. Có thể thấy ô pixel; số liệu và file kết quả gốc không đổi.
- **Kích thước thật:** xem theo chiều rộng pixel thay vì kéo đầy khung. **Vừa khung:** chế độ co giãn thông thường.
- Muốn thuật toán học nhiều chi tiết hơn, chọn cạnh xử lý 320 hoặc 400 và chạy lại; đây là thí nghiệm mới, có thể đổi cụm và SSE. Để tái lập bảng cũ vẫn dùng 200.
- Trong **Kết quả nhanh → So sánh ảnh → Xem rõ chi tiết**, chọn cạnh 600–1600 rồi **Tạo bản lớn**. App đọc lại ảnh từ file (không phóng to nếu file vốn nhỏ), gán từng pixel vào các tâm đã học, có hỗ trợ XY chuẩn hóa theo kích thước bản lớn. Không chạy lại tách/gộp. Bảng số liệu chính vẫn thuộc ảnh xử lý nhỏ; không dùng số đó làm phép đo cho bản lớn.
- Bản lớn có file PNG tải riêng. **Xem thêm bản làm nét nhẹ** áp dụng UnsharpMask chỉ cho bản trình bày, có thể tạo màu mới/viền. Ảnh này được ghi rõ tên `_presentation_sharpened`, không dùng tính histogram, SSE hay đánh giá phân cụm.

### Trọng tâm trình bày tạm thời

Bám góp ý đã biết của giảng viên: chỉ ra phép gán và tâm trung bình → dừng trước/sau một lần tách hoặc gộp → giải thích điều kiện bằng số liệu → xem pixel đổi nhãn và histogram → so sánh K-means cùng ảnh. Phần cải thiện độ nét phục vụ quan sát, không được trình bày là cải tiến thuật toán ISODATA. Cần cập nhật thêm khi có nhận xét cụ thể của buổi giữa kỳ.

## Đọc thông số và kết luận phương pháp nào tốt hơn

Giao diện có **Đọc cấu hình**, **Từ điển chỉ số** và **So sánh thế nào cho đúng?**. Mở các mục này khi cần giải thích, giữ đóng khi trình chiếu ảnh. Histogram được đặt cạnh vùng pixel của cụm; bảng tâm có tên kênh màu. Ba ô kết quả tách riêng SSE/pixel, MAE RGB so ảnh gốc và thời gian, không cộng thành điểm thắng chung.

| Mục tiêu | Tiêu chí / cách chọn |
|---|---|
| Giữ đặc trưng của ảnh | SSE/pixel nhỏ hơn, với cùng ảnh, không gian, trọng số và số tâm. |
| Giữ màu ảnh hiển thị | MAE RGB so ảnh gốc nhỏ hơn. Khác MAE trong khảo sát tham số (mốc là cấu hình đầu). |
| Cần số màu cố định | K-means kiểm soát số tâm yêu cầu dễ hơn; số màu phân biệt vẫn có thể ít hơn khi trùng/rỗng. |
| Khảo sát số nhóm chưa rõ | ISODATA có tách/gộp/loại; vẫn phụ thuộc ngưỡng, không bảo đảm tìm K tối ưu. |
| Loại nhóm nhỏ nghi là nhiễu | ISODATA có θN, nhưng chi tiết quan trọng ít pixel cũng có thể mất. Cần quan sát vùng ảnh. |
| Tốc độ | Đo lặp lại cùng môi trường; báo trung vị. Không dùng số vòng thay cho thời gian vì chi phí mỗi vòng khác nhau. |
| Ổn định | Chạy nhiều seed; đo biến thiên SSE, K cuối và ARI giữa các lần. Khi kiểm tra K-means nên giữ K cố định để tách ảnh hưởng seed khỏi ảnh hưởng K. |
| Phân đoạn đúng đối tượng | Cần nhãn chuẩn; ARI với nhãn chuẩn hoặc IoU sau ghép cụm đúng cách. Histogram/SSE chưa đủ. |

### Ví dụ đo trên dự án

Xem [bảng số liệu và cấu hình](../results/comparison_20261121/RESULTS.md). Seed=0, cạnh=200, ISODATA K=5/init=10, θS=25/θc=30/L=2, tối đa 50 vòng; K-means cùng số tâm cuối, một khởi tạo. Đây là năm cặp thực nghiệm, chưa là đánh giá tổng quát.

- **Cà phê, Lab, 7 tâm:** SSE/pixel ISODATA ≈186,969, K-means ≈194,368; MAE RGB ≈10,708 và 10,863. ISODATA ít sai lệch theo cả hai tiêu chí trong lần chạy này. K-means chạy đủ 50 vòng, API chưa trả cờ hội tụ.
- **Đồng xu, xám, 5 tâm:** SSE/pixel ≈121,369 và 120,824; MAE ≈9,329 và 9,245. K-means tốt hơn nhẹ về giữ mức sáng trong cấu hình này.
- **Bốn vùng màu, RGB, 4 tâm:** hai phương pháp bằng nhau về SSE/pixel ≈240,707 và MAE ≈7,147; K-means có thời gian thấp hơn ở lần đo này.
- **Phong cảnh và mèo Chelsea:** K-means có SSE Lab thấp hơn nhẹ, ISODATA có MAE RGB thấp hơn nhẹ. Hai chỉ số đo hai mục tiêu khác nhau, nên không có một bên thắng mọi mặt.

Không gọi các khác biệt nhỏ là ưu thế chắc chắn; cần nhiều seed và đo lặp thời gian. Nguồn định nghĩa chỉ số: [scikit-learn clustering](https://scikit-learn.org/stable/modules/clustering.html), [ARI](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.adjusted_rand_score.html). Dự án đang so sánh hai bản cài NumPy, không dùng estimator sklearn để tạo các kết quả này.

## Mô phỏng và histogram theo góp ý giảng viên — 21/11/2026

Nội dung triển khai: **Cài đặt các bước gán cụm và cập nhật tâm; mô phỏng từng thao tác loại, tách hoặc gộp với trạng thái trước–sau; kết hợp histogram phân tích phân bố pixel trong cụm và so sánh với K-means trên cùng tập ảnh.**

### Trình diễn từng bước

1. Chọn ảnh, cấu hình bên trái rồi chuyển **Mô phỏng từng bước** (không cần bấm Phân cụm ảnh).
2. Bấm **Khởi tạo / bắt đầu lại**: chỉ khởi tạo tâm, chưa gán pixel.
3. Bấm **Tiến một bước**: xem nhãn sau gán, ảnh phân cụm, histogram và số pixel mỗi cụm. Mở **Xem phép tính trên một pixel và một cụm** để đọc vector pixel, khoảng cách đến từng tâm, số điểm, tổng và trung bình cụm.
4. Bấm tiếp: loại cụm nhỏ/gán lại, rồi cập nhật tâm. Chỉ công thức trung bình và độ dịch tâm.
5. Bấm tiếp: xét tách hoặc gộp. So sánh bảng tâm trước–sau. Bảng tách ghi sigma, chiều tách và điều kiện accepted; bảng gộp ghi cặp được chọn, khoảng cách, số điểm và tâm mới có trọng số.
6. Ở bước tách/gộp chưa có nhãn mới, nên app không dựng ảnh bằng nhãn cũ. Bấm tiếp để xem ảnh sau khi gán lại ở vòng sau.
7. **Lùi một bước** chỉ xem lại trạng thái đã lưu; tiến vượt bước xa nhất mới thực thi thêm. Đổi ảnh/tham số làm mất phiên mô phỏng cũ. **Kết quả cuối** hiển thị cờ hội tụ riêng với hết vòng.

Để dễ thấy tách: thử ảnh **Bốn vùng màu**, RGB, tắt Khởi tạo bằng K, init_k=1, K=5, θS=10. Để dễ thấy gộp: cùng ảnh, init_k=10, K=3, θc=60, L=2. Đây là cấu hình minh họa cơ chế, không phải tham số tối ưu. Trong bản cài đặt, lựa chọn nhánh phụ thuộc số cụm và số thứ tự vòng; không ép một sự kiện xảy ra khi chưa đủ điều kiện.

### Đọc histogram và đối chiếu K-means

- Chọn **Histogram & tập ảnh**, bấm **Phân tích ảnh đang chọn**. Ba ảnh dùng cùng đầu vào đã resize.
- Histogram RGB đầu vào/đầu ra dùng chung bin 8 mức và số pixel. Đầu ra có ít mức màu vì dùng màu tâm; số đỉnh không bằng số cụm nói chung.
- Chọn phương pháp, kênh và cụm để xem histogram **pixel gốc thuộc cụm**, kèm ảnh làm nổi cụm. Biểu đồ số pixel theo ID cụm ở dưới là biểu đồ quy mô, không phải histogram cường độ.
- Hai cụm có histogram một kênh chồng nhau vẫn có thể khác ở kênh khác hoặc XY. ID cụm không tương ứng giữa hai phương pháp hoặc giữa các bước tách/gộp.
- Chọn cùng bộ ảnh ở **Tập ảnh dùng chung cho hai phương pháp**, bấm **So sánh cả tập ảnh**, tải CSV và xem từng cặp ảnh kết quả.
- K-means dùng K bằng số tâm cuối ISODATA trên mỗi ảnh, một khởi tạo, cùng seed và giới hạn vòng. Hai phương pháp không nhất thiết có cùng tâm ban đầu. Tol ISODATA=0,1; K-means=0,0001; cột hội tụ K-means để trống vì API không trả cờ này.
- Ngưỡng pixel tối thiểu được tính lại từ cùng tỷ lệ % cho từng ảnh. So sánh SSE trong từng cặp cùng đặc trưng; thời gian phụ thuộc máy. Không suy từ SSE/histogram sang độ chính xác nhận diện đối tượng.

### Liên kết với mã nguồn

- `core/isodata.py`: `isodata_steps()` thực thi từng thao tác và yield trạng thái; `isodata()` chạy hết cùng bộ máy, giữ đầu ra cho CLI/demo nhanh.
- `demo/demo_learning.py`: điều khiển tiến/lùi, giải thích phép tính, histogram và so sánh tập ảnh.
- `tests/test_demo_learning.py`: kiểm tra gán gần nhất, tâm trung bình, công thức tách/gộp, khớp kết quả chạy nhanh và bảo toàn số pixel histogram.

## Mở ứng dụng

Tại thư mục gốc dự án, chạy trong PowerShell:

```powershell
.\venv\Scripts\python.exe -m streamlit run streamlit_app.py --server.address=127.0.0.1 --server.port=8501
```

Mở **http://127.0.0.1:8501**. Giữ terminal đang chạy; Ctrl+C để dừng. Có thể chạy `./run_web.ps1` nếu chính sách PowerShell trên máy cho phép chạy script. Trên máy khác, tạo venv và cài `requirements.txt` theo README trước.

Đây là app chạy trên máy bạn; không cần tài khoản hay dịch vụ AI. Server chưa được triển khai lên Internet. Sau khi cài thư viện, xử lý ảnh không cần Internet; một số biểu tượng của giao diện có thể phụ thuộc tài nguyên font của trình duyệt.

## Các thao tác

1. Lần mở đầu hiển thị kết quả ảnh phong cảnh mẫu với cấu hình mặc định.
2. Chọn **Tải ảnh lên** và chọn/kéo thả PNG, JPG hoặc WEBP; hoặc chọn ảnh khác trong bộ ảnh mẫu.
3. Chọn Lab/RGB/Xám, K. Mặc định **Khởi tạo bằng K** được bật; tắt nếu muốn đặt riêng số tâm ban đầu. Mở **Tham số nâng cao** để đổi ngưỡng, seed, kích thước hoặc XY.
4. Bấm **Phân cụm ảnh**. Khi thay ảnh hoặc tham số, kết quả cũ được ẩn để không nhầm với cấu hình mới.
5. Trong **So sánh ảnh**, chuyển ISODATA/K-means để xem đầu ra cạnh ảnh đầu vào. K-means dùng cùng số tâm cuối của ISODATA.
6. Trong **Khảo sát tham số**, chọn yếu tố và bấm **Chạy 4 cấu hình**. Xem bốn ảnh, MAE/ARI và tải ZIP. Trong **Quá trình phân cụm**, xem số cụm, SSE và nhật ký từng vòng.
7. Trong **Hiểu thuật toán**, xem ý nghĩa các thao tác và công thức trung bình/SSE.
8. **Tải ảnh kết quả** xuất PNG của phương pháp đang chọn; **Tải thông số ISODATA** luôn xuất JSON của ISODATA.

## Kịch bản demo 2 phút

- 20 giây: chỉ ảnh gốc và ảnh ISODATA, giải thích màu đại diện của từng cụm.
- 30 giây: mở ngưỡng gộp, tăng từ 30 lên 50, bấm chạy lại; đọc số cụm thực tế, không hứa trước rằng mọi ảnh đều giảm K.
- 30 giây: mở biểu đồ, chỉ vòng có sự kiện gộp/tách. Giải thích số cụm ổn định khác với hội tụ.
- 20 giây: chuyển sang K-means cùng K, nói rõ SSE chỉ là sai số đặc trưng, không phải độ chính xác nhận diện vật thể.
- 20 giây: tải PNG và JSON để lưu kết quả. Chuẩn bị ảnh kết quả offline dự phòng.

## Phạm vi và cách đọc số liệu

- File tối đa 12 MB, tối đa 20 triệu pixel trước khi thu nhỏ. Ảnh hỏng được báo lỗi. Ảnh có độ trong suốt được ghép nền trắng; hướng EXIF được áp dụng.
- Cạnh xử lý tối đa mặc định 640 pixel, tùy chỉnh 120–800. Bài mô phỏng đặt sẵn 200 pixel. Ảnh kết quả chính tải về có kích thước xử lý, không phải độ phân giải file gốc.
- Web dùng Pillow/Lanczos và xử lý EXIF/alpha, trong khi CLI cũ dùng OpenCV/INTER_AREA. Do đó số liệu web có thể khác bảng batch cũ, kể cả khi chọn cùng kích thước. Khi báo cáo dùng JSON của đúng lần chạy web.
- θN = max(1, int(tỷ lệ phần trăm × tổng pixel / 100)). ISODATA dùng tol=0.1. K-means một khởi tạo, cùng seed và giới hạn vòng, tol mặc định 1e-4; tiêu chí dừng không giống nhau.
- Thời gian chỉ đo thuật toán ISODATA ở lần tính. Bộ nhớ đệm có tối đa 8 kết quả mỗi hàm; khi lặp lại cấu hình, số thời gian hiển thị là lần tính đã lưu, không phải thời gian bấm nút mới.
- Nhãn “Đã đạt giới hạn vòng lặp” không phải lỗi chương trình: kết quả có thể chưa hội tụ. K là định hướng, không phải số đối tượng được bảo đảm.
- Ảnh tải lên không tự ghi xuống thư mục dự án. Dữ liệu xử lý nằm trong bộ nhớ ứng dụng và cache trong tiến trình.

## Kiểm tra đã thực hiện

- 4 kiểm thử backend: tải/thu nhỏ/xuất ảnh, file lỗi, nền trong suốt, ảnh xám+XY và ảnh quá ít pixel.
- 5 kiểm thử lõi ISODATA hiện có.
- 3 kiểm thử khảo sát: phân biệt K riêng/K+init, bất biến khi đổi tên nhãn, đường biên không sửa ảnh gốc và cấu trúc ZIP.
- 2 AppTest: đổi K/ảnh và ẩn kết quả cũ; chạy khảo sát 4 cấu hình; upload ảnh bằng dữ liệu file rồi phân cụm.
- Lần nâng cấp 19/11: Agent API chạy server thật kiểm tra biên cụm, ảnh cà phê, khảo sát ngưỡng gộp; tải và giải mã thành công PNG, JSON và ZIP đủ bốn ảnh.
- Agent API trên server thật: trang kết quả, K-means, hai biểu đồ, công thức, đổi tham số, nút chạy, trạng thái chờ upload; đã tải và đọc được PNG/JSON.
- `ty check` cho `streamlit_app.py` và `demo/demo_backend.py`.
- Chưa kiểm tra trực quan ở trình duyệt hoặc chọn file qua hộp thoại hệ điều hành vì kết nối browser automation của phiên làm việc không khả dụng. Phần giải mã file upload và nút uploader đã được kiểm tra riêng, nhưng cần bạn thử kéo thả một ảnh trên trình duyệt của máy trước buổi báo cáo.

## Tài liệu và số liệu ngày 20/11/2026

Đọc [hướng dẫn vấn đáp và demo đầy đủ](BAO_CAO_VAN_DAP_DEMO_20261120.md) hoặc [PDF 15 trang](../output/pdf/BAO_CAO_ISODATA_20261120.pdf). Ưu tiên demo A (K) và B (ngưỡng gộp), phần còn lại để trả lời khi được hỏi. Ảnh có sẵn, không phải tải lại trên lớp.

Để tái tạo 32 lần chạy: `venv/Scripts/python.exe -m scripts.build_demo_evidence`. Kết quả ghi vào `results/report_20261120/`, ghi đè bộ bằng chứng cùng tên. Muốn tạo lại PDF, cài `reportlab` và `pymupdf`, rồi chạy `venv/Scripts/python.exe -m scripts.build_report_pdf`; script sử dụng phông Arial tại `C:/Windows/Fonts/`. Không cần các thư viện tạo PDF để chạy web.
