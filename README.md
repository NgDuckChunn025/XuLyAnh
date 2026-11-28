# XuLyAnh — Phân cụm ảnh bằng ISODATA

BTL môn Xử lý ảnh và Thị giác máy tính. Cài đặt NumPy, phân cụm pixel bằng màu RGB/Lab/gray và tùy chọn tọa độ XY; so sánh với K-means.

## Cài đặt và kiểm tra nhanh

Khuyến nghị Python 3.13, chạy từ thư mục gốc dự án:

```powershell
python -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements-tested.txt
.\venv\Scripts\python.exe -m unittest discover -s tests -v
.\run_web.ps1
```

`requirements-tested.txt` giữ phiên bản các thư viện trực tiếp đã kiểm tra ngày 28/11/2026, không phải khóa toàn bộ thư viện phụ thuộc. `requirements.txt` cho cài đặt linh hoạt hơn. Muốn tạo PDF: cài thêm `requirements-report.txt`; script PDF hiện cần phông Arial trên Windows. Không cần thư viện PDF để mở web.

Một lệnh chung cho tất cả công cụ (hỗ trợ tiếng Việt trong terminal):

```powershell
.\venv\Scripts\python.exe -m scripts
.\venv\Scripts\python.exe -m scripts run_isodata --help
.\venv\Scripts\python.exe -m scripts demo_formulas
.\venv\Scripts\python.exe -m scripts run_isodata images/phongcanh.jpg --space lab
.\venv\Scripts\python.exe -m scripts build_demo_evidence
```

Lệnh đầu liệt kê công cụ; các đối số sau tên công cụ được chuyển tới script tương ứng. Đường dẫn tương đối tính từ gốc dự án. Các lệnh tạo bằng chứng/PDF vẫn ghi đè đầu ra cùng tên. Cách chạy `python -m scripts.ten_script` trước đây vẫn dùng được.

GitHub Actions tại `.github/workflows/tests.yml` được cấu hình để chạy kiểm thử và ví dụ công thức trên Windows/Linux khi push hoặc tạo pull request, dùng Python 3.13. Trạng thái chạy thực tế xem trong tab **Actions** sau khi đưa thay đổi lên GitHub; kiểm tra cục bộ không thay thế kết quả CI.

## Demo web — ISODATA Studio

**24/11 — theo dõi và kiểm chứng:** mô phỏng có ID tâm xuyên suốt, quan hệ tách/gộp, vùng pixel của nhánh đang chọn và biểu đồ số tâm/SSE theo bước. Phần thí nghiệm hỗ trợ 3/5/10 seed, hai chế độ so sánh số tâm, bốn ảnh kiểm chứng, ARI nhãn chuẩn và xuất CSV. Đã tạo [80 dòng thử nghiệm](results/upgrade_20261124/trials.csv) và [bảng tổng hợp](results/upgrade_20261124/summary.csv). Xem [hướng dẫn và kịch bản báo cáo](docs/DEMO_WEB.md).

**Đầu vào rõ hơn:** mặc định xử lý thật ở cạnh 640 px (tùy chọn đến 800), bản xem ảnh nguồn tối đa 1200 px. Các bài mô phỏng giữ 200 px để chạy nhanh. Bảng **Kết luận theo tiêu chí** đưa ra lựa chọn có điều kiện và nêu rõ điểm chưa đủ bằng chứng. [Số liệu mới với cạnh tối đa 640](results/comparison_20261123_640/RESULTS.md).

**23/11 — ảnh và trình diễn:** có nút mở bài tách/gộp, lựa chọn xem rõ pixel, bản lớn 600–1600 px gán theo tâm đã học và bản làm nét riêng cho trình bày. Ảnh hậu xử lý không thay đổi chỉ số phân cụm. Xem [cách dùng và giới hạn](docs/DEMO_WEB.md).

**Theo góp ý giảng viên (21/11):** cài đặt gán cụm và cập nhật tâm; mô phỏng từng bước cơ chế loại/tách/gộp; dùng histogram để phân tích phân bố pixel trong các cụm; so sánh ISODATA với K-means trên cùng tập ảnh.

Chọn **Mô phỏng từng bước** để khởi tạo và bấm tiến/lùi từng thao tác thật. Chọn **Histogram & tập ảnh** để xem phân bố kênh màu, vùng pixel của cụm, hoặc chạy hai thuật toán trên cùng bộ ảnh và xuất CSV. Hướng dẫn cụ thể ở [DEMO_WEB.md](docs/DEMO_WEB.md).

Giao diện có giải thích từng tham số, từ điển chỉ số và kết luận theo ba tiêu chí riêng: SSE/pixel, MAE RGB so ảnh gốc, thời gian. Xem [5 cặp thực nghiệm ISODATA–K-means](results/comparison_20261121/RESULTS.md); tái tạo bằng `venv/Scripts/python.exe -m scripts.build_comparison_evidence`. Một seed chưa đủ kết luận độ ổn định hoặc ưu thế tổng quát.

```powershell
.\venv\Scripts\python.exe -m streamlit run streamlit_app.py --server.address=127.0.0.1 --server.port=8501
```

Mở **http://127.0.0.1:8501** để tải ảnh, chỉnh tham số, xem ảnh trước/sau, so sánh K-means, xem quá trình và tải PNG/JSON. Có sẵn 10 ảnh mẫu, hiển thị biên cụm và khảo sát 4 cấu hình cạnh nhau với ZIP kết quả. Xem [hướng dẫn demo web](docs/DEMO_WEB.md).

**Chuẩn bị báo cáo ngày 20/11/2026:** [PDF 15 trang](output/pdf/BAO_CAO_ISODATA_20261120.pdf) · [bản Markdown](docs/BAO_CAO_VAN_DAP_DEMO_20261120.md) · [32 lần chạy kiểm chứng](results/report_20261120/RESULTS.md) · [nguồn ảnh mới](images/demo/SOURCES.md). Tài liệu có giải thích công thức, ảnh hưởng tham số, nguyên nhân đổi K mà ảnh vẫn giống, 22 câu vấn đáp, kịch bản demo và phân công nhóm.

## Chạy trên Windows PowerShell

Chạy từ thư mục gốc dự án. Môi trường `venv` hiện có đủ thư viện; Python toàn hệ thống có thể thiếu scikit-learn.

```powershell
.\venv\Scripts\python.exe -m unittest tests.test_isodata -v
.\venv\Scripts\python.exe -m tests.test_2d
.\venv\Scripts\python.exe -m scripts.run_isodata images/phongcanh.jpg --space lab -k 5 --init-k 10 -I 50 --verbose
.\venv\Scripts\python.exe -m scripts.run_batch_isodata
```

Trên máy mới: tạo môi trường bằng `python -m venv venv`, rồi cài bằng `.\venv\Scripts\python.exe -m pip install -r requirements.txt`.

## Thành phần

```text
BTL_ISODATA/
├── core/               # ISODATA, K-means, xử lý đặc trưng ảnh
├── demo/               # Giao diện, mô phỏng, histogram, so sánh
├── scripts/            # CLI, thực nghiệm, tạo ảnh và báo cáo
├── tests/              # Kiểm thử thuật toán và web
├── docs/               # Hướng dẫn, công thức, báo cáo
├── images/             # Ảnh đầu vào và nguồn ảnh
├── results/            # Kết quả thực nghiệm dùng cho báo cáo
├── output/             # Báo cáo PDF đã xuất
├── .streamlit/         # Cấu hình giao diện
├── streamlit_app.py    # Điểm khởi chạy web (giữ nguyên)
├── run_web.ps1         # Mở demo trên Windows
├── requirements.txt
└── README.md
```

Chạy lệnh từ thư mục gốc. Các script đã chuyển sang dạng module: ví dụ `python -m scripts.run_isodata images/phongcanh.jpg`; không chạy trực tiếp `python scripts/run_isodata.py`. Chạy toàn bộ kiểm thử bằng `python -m unittest discover -s tests -v`.

`venv/`, `tmp/` và cache là dữ liệu cục bộ, được bỏ qua bởi `.gitignore`. Ảnh mẫu, kết quả minh chứng và báo cáo vẫn được giữ để người xem GitHub có thể đối chiếu. Các file cache `.pyc` từng được theo dõi đã được loại khỏi cây nguồn; dùng `git add -A` để ghi nhận cả việc di chuyển và loại file cache khi chuẩn bị commit.

- `core/isodata.py`: thuật toán, các cơ chế loại/tách/gộp và lịch sử vòng lặp.
- `core/kmeans.py`: baseline tự viết.
- `core/utils.py`: đọc, chuyển đặc trưng và dựng lại ảnh.
- `scripts/run_isodata.py`: demo một ảnh, hiển thị thêm K-means cùng số cụm cuối.
- `scripts/run_batch_isodata.py`: thực nghiệm RGB/Lab trên toàn bộ ảnh, lưu CSV, PNG, lịch sử JSON và cấu hình môi trường vào thư mục con mới.
- `tests/test_isodata.py`: kiểm thử hồi quy SSE, dữ liệu/tham số lỗi, ảnh đồng màu và trạng thái hội tụ.
- `tests/test_2d.py`: bốn tình huống trực quan; trả mã lỗi nếu kiểm tra thất bại.
- [Hướng dẫn báo cáo tiến độ](docs/BAO_CAO_TIEN_DO.md).
- [Hiểu công thức, ánh xạ code và luyện vấn đáp](docs/HIEU_ISODATA_VA_VAN_DAP.md).
- [Phân công nhóm 3 người và lịch chuẩn bị](docs/PHAN_CONG_NHOM_3_NGUOI.md).

## Bổ sung để giải thích và khảo sát thuật toán

```powershell
.\venv\Scripts\python.exe -m scripts.demo_formulas
.\venv\Scripts\python.exe -m scripts.run_sensitivity
```

`scripts/demo_formulas.py` kiểm chứng ví dụ bốn điểm bằng chính các hàm tách/gộp; có kiểm tra liên hệ SSE–phương sai và mức tăng SSE khi gộp. `scripts/run_sensitivity.py` mặc định chạy ảnh phong cảnh Lab với 7 cấu hình × 3 seed, thay từng tham số so với cấu hình cơ sở; xuất JSON, bảng Markdown và biểu đồ vào thư mục con mới trong `results/sensitivity/`.

Xem [kết quả khảo sát ngày 14/11](results/sensitivity/20261114_002842_746678/RESULTS.md). Khảo sát này chỉ bao phủ một ảnh, chưa phải tối ưu tham số hoặc kết luận tổng quát trên cả bộ dữ liệu.

## Cách đọc kết quả

`history['sse']` giữ trạng thái trong từng vòng, trước tách/gộp. Dùng `history['final_sse']` để đánh giá nhãn và tâm thực sự trả về. Không thay thế lịch sử bằng SSE cuối vì hai giá trị mô tả hai thời điểm khác nhau.

K là định hướng; `init_k` là số tâm ban đầu. `theta_N` là kích thước cụm tối thiểu, `theta_S` là ngưỡng độ lệch chuẩn để tách, `theta_c` là ngưỡng khoảng cách để gộp, L là số cặp gộp tối đa mỗi vòng. Các ngưỡng phụ thuộc thang đo đặc trưng. Lab đang dùng mã hóa 8-bit của OpenCV.

Batch hiện chạy một khởi tạo/phương pháp, cùng giới hạn 50 vòng nhưng tiêu chí dừng khác nhau (ISODATA: dịch chuyển tâm tối đa <= 0.1 và hai vòng không đổi cấu trúc; K-means: chuẩn dịch chuyển toàn bộ tâm < 1e-4). K-means chưa xuất cờ hội tụ nên cột này để trống. Thời gian chỉ đo thuật toán. Silhouette dùng cùng mẫu tối đa 2.000 pixel trong mỗi cấu hình.

Không so trực tiếp SSE khác không gian đặc trưng hoặc khác số cụm để khẳng định phương pháp tốt hơn. SSE thấp không chứng minh nhận diện đối tượng đúng. Đây là phân cụm pixel, chưa phải phân đoạn ngữ nghĩa. Thực nghiệm một seed là kết quả bước đầu; nguồn ảnh và tài liệu thuật toán cần bổ sung vào báo cáo cuối kỳ.
