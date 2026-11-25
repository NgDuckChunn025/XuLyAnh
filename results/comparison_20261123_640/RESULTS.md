# So sánh ISODATA và K-means theo từng tiêu chí

Cùng ảnh xử lý cạnh tối đa 640, cùng đặc trưng, seed=0, giới hạn 50 vòng. ISODATA: K=5, init_k=5, θS=25, θc=30, L=2, cụm tối thiểu 0,2%. K-means: K bằng số tâm cuối ISODATA, một khởi tạo. Cùng seed không có nghĩa cùng tâm ban đầu. Ảnh nguồn nhỏ hơn cạnh yêu cầu không được phóng lên. Cấu hình đầy đủ trong configurations.json.

Đây là 5 cặp chạy với một seed. Chưa đủ đánh giá ổn định hoặc tốc độ tổng quát. SSE/pixel và MAE RGB đều nhỏ hơn là ít sai lệch hơn theo tiêu chí tương ứng; không phải độ chính xác đối tượng.

| Ảnh | Phương pháp | Tâm cuối | SSE/pixel | MAE RGB so ảnh gốc | Giây | Hội tụ |
|---|---|---:|---:|---:|---:|---|
| phongcanh | ISODATA | 5 | 520.668 | 18.714 | 1.1399 | Có |
| phongcanh | K-means | 5 | 520.662 | 18.707 | 4.9283 | Không có cờ |
| coffee | ISODATA | 5 | 304.939 | 13.280 | 2.2034 | Có |
| coffee | K-means | 5 | 318.453 | 14.306 | 3.9301 | Không có cờ |
| chelsea | ISODATA | 4 | 210.054 | 11.460 | 1.8412 | Có |
| chelsea | K-means | 4 | 210.037 | 11.419 | 2.7440 | Không có cờ |
| coins | ISODATA | 5 | 126.416 | 9.510 | 0.5523 | Có |
| coins | K-means | 5 | 126.416 | 9.510 | 0.5484 | Không có cờ |
| four_regions | ISODATA | 4 | 432.982 | 9.593 | 0.2081 | Có |
| four_regions | K-means | 4 | 4189.270 | 23.514 | 1.0423 | Không có cờ |

MAE RGB đo sau khi dựng ảnh và làm tròn. Với ảnh xám từ ảnh màu, việc mất màu là một phần mục tiêu chuyển xám, không nên dùng MAE RGB để xếp hạng giữa chế độ xám và chế độ màu.

Nhãn tham khảo và định nghĩa chỉ số: [scikit-learn clustering](https://scikit-learn.org/stable/modules/clustering.html). Mã thuật toán được so sánh ở đây là bản NumPy của dự án, không phải estimator sklearn.