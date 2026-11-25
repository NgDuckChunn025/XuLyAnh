# So sánh ISODATA và K-means theo từng tiêu chí

Cùng ảnh xử lý cạnh tối đa 200, cùng đặc trưng, seed=0, giới hạn 50 vòng. ISODATA: K=5, init_k=10, θS=25, θc=30, L=2, cụm tối thiểu 0,2%. K-means: K bằng số tâm cuối ISODATA, một khởi tạo. Cùng seed không có nghĩa cùng tâm ban đầu. Cấu hình đầy đủ trong configurations.json.

Đây là 5 cặp chạy với một seed. Chưa đủ đánh giá ổn định hoặc tốc độ tổng quát. SSE/pixel và MAE RGB đều nhỏ hơn là ít sai lệch hơn theo tiêu chí tương ứng; không phải độ chính xác đối tượng.

| Ảnh | Phương pháp | Tâm cuối | SSE/pixel | MAE RGB so ảnh gốc | Giây | Hội tụ |
|---|---|---:|---:|---:|---:|---|
| phongcanh | ISODATA | 7 | 311.229 | 14.637 | 0.3050 | Có |
| phongcanh | K-means | 7 | 311.226 | 14.645 | 0.1802 | Không có cờ |
| coffee | ISODATA | 7 | 186.969 | 10.708 | 0.0798 | Có |
| coffee | K-means | 7 | 194.368 | 10.863 | 0.2127 | Không có cờ |
| chelsea | ISODATA | 4 | 207.185 | 11.339 | 0.2816 | Có |
| chelsea | K-means | 4 | 207.128 | 11.426 | 0.3032 | Không có cờ |
| coins | ISODATA | 5 | 121.369 | 9.329 | 0.1926 | Có |
| coins | K-means | 5 | 120.824 | 9.245 | 0.0551 | Không có cờ |
| four_regions | ISODATA | 4 | 240.707 | 7.147 | 0.1855 | Có |
| four_regions | K-means | 4 | 240.707 | 7.147 | 0.0477 | Không có cờ |

MAE RGB đo sau khi dựng ảnh và làm tròn. Với ảnh xám từ ảnh màu, việc mất màu là một phần mục tiêu chuyển xám, không nên dùng MAE RGB để xếp hạng giữa chế độ xám và chế độ màu.

Nhãn tham khảo và định nghĩa chỉ số: [scikit-learn clustering](https://scikit-learn.org/stable/modules/clustering.html). Mã thuật toán được so sánh ở đây là bản NumPy của dự án, không phải estimator sklearn.