# Kết quả kiểm chứng cho báo cáo ngày 20/11/2026

Cùng pipeline Pillow/Lanczos của web app, cạnh tối đa 200, seed=0. Thời gian phụ thuộc máy; chưa đánh giá nhiều seed. ARI so sánh với ca đầu tiên, không phải accuracy.

## landscape_k — K định hướng (giữ số tâm ban đầu)
Ảnh: `images/phongcanh.jpg`. Cơ sở: `{'space': 'lab', 'use_xy': False, 'xy_weight': 0.25, 'K': 5, 'init_k': 10, 'theta_N': 60, 'theta_S': 25.0, 'theta_c': 30.0, 'L': 2, 'max_iter': 50, 'seed': 0, 'compare': False}`.

| Giá trị | K | init_k | Cụm cuối | Vòng | Hội tụ | SSE | MAE RGB | ARI |
|---:|---:|---:|---:|---:|---|---:|---:|---:|
| 3 | 3 | 10 | 7 | 20 | True | 9336861 | 0.000 | 1.0000 |
| 5 | 5 | 10 | 7 | 20 | True | 9336861 | 0.000 | 1.0000 |
| 7 | 7 | 10 | 7 | 22 | True | 9336869 | 0.015 | 0.9991 |
| 9 | 9 | 10 | 7 | 22 | True | 9336869 | 0.015 | 0.9991 |

![K định hướng (giữ số tâm ban đầu)](landscape_k.png)

## landscape_linked — K và số tâm ban đầu cùng thay đổi
Ảnh: `images/phongcanh.jpg`. Cơ sở: `{'space': 'lab', 'use_xy': False, 'xy_weight': 0.25, 'K': 5, 'init_k': 10, 'theta_N': 60, 'theta_S': 25.0, 'theta_c': 30.0, 'L': 2, 'max_iter': 50, 'seed': 0, 'compare': False}`.

| Giá trị | K | init_k | Cụm cuối | Vòng | Hội tụ | SSE | MAE RGB | ARI |
|---:|---:|---:|---:|---:|---|---:|---:|---:|
| 2 | 2 | 2 | 4 | 22 | True | 19175034 | 0.000 | 1.0000 |
| 4 | 4 | 4 | 5 | 20 | True | 13314855 | 16.368 | 0.6142 |
| 8 | 8 | 8 | 7 | 19 | True | 9337036 | 18.021 | 0.5474 |
| 12 | 12 | 12 | 8 | 22 | True | 8028046 | 18.931 | 0.5173 |

![K và số tâm ban đầu cùng thay đổi](landscape_linked.png)

## coffee_merge — Ngưỡng gộp θc
Ảnh: `images/demo/coffee.png`. Cơ sở: `{'space': 'lab', 'use_xy': False, 'xy_weight': 0.25, 'K': 5, 'init_k': 10, 'theta_N': 53, 'theta_S': 25.0, 'theta_c': 30.0, 'L': 2, 'max_iter': 50, 'seed': 0, 'compare': False}`.

| Giá trị | K | init_k | Cụm cuối | Vòng | Hội tụ | SSE | MAE RGB | ARI |
|---:|---:|---:|---:|---:|---|---:|---:|---:|
| 10.0 | 5 | 10 | 10 | 42 | True | 3264412 | 0.000 | 1.0000 |
| 25.0 | 5 | 10 | 8 | 15 | True | 4290358 | 7.835 | 0.6245 |
| 45.0 | 5 | 10 | 4 | 21 | True | 10628833 | 14.441 | 0.4619 |
| 70.0 | 5 | 10 | 4 | 50 | False | 10755216 | 13.963 | 0.4826 |

![Ngưỡng gộp θc](coffee_merge.png)

## coffee_split — Ngưỡng tách θS
Ảnh: `images/demo/coffee.png`. Cơ sở: `{'space': 'lab', 'use_xy': False, 'xy_weight': 0.25, 'K': 5, 'init_k': 10, 'theta_N': 53, 'theta_S': 25.0, 'theta_c': 30.0, 'L': 2, 'max_iter': 50, 'seed': 0, 'compare': False}`.

| Giá trị | K | init_k | Cụm cuối | Vòng | Hội tụ | SSE | MAE RGB | ARI |
|---:|---:|---:|---:|---:|---|---:|---:|---:|
| 10.0 | 5 | 10 | 8 | 50 | False | 4391393 | 0.000 | 1.0000 |
| 20.0 | 5 | 10 | 7 | 16 | True | 4973369 | 2.022 | 0.9176 |
| 35.0 | 5 | 10 | 7 | 16 | True | 4973369 | 2.022 | 0.9176 |
| 60.0 | 5 | 10 | 7 | 16 | True | 4973369 | 2.022 | 0.9176 |

![Ngưỡng tách θS](coffee_split.png)

## four_k — K định hướng (giữ số tâm ban đầu)
Ảnh: `images/demo/four_regions.png`. Cơ sở: `{'space': 'rgb', 'use_xy': False, 'xy_weight': 0.25, 'K': 5, 'init_k': 10, 'theta_N': 80, 'theta_S': 25.0, 'theta_c': 30.0, 'L': 2, 'max_iter': 50, 'seed': 0, 'compare': False}`.

| Giá trị | K | init_k | Cụm cuối | Vòng | Hội tụ | SSE | MAE RGB | ARI |
|---:|---:|---:|---:|---:|---|---:|---:|---:|
| 3 | 3 | 10 | 4 | 6 | True | 9628275 | 0.000 | 1.0000 |
| 5 | 5 | 10 | 4 | 8 | True | 9628275 | 0.000 | 1.0000 |
| 7 | 7 | 10 | 4 | 10 | True | 9628275 | 0.000 | 1.0000 |
| 9 | 9 | 10 | 4 | 10 | True | 9628275 | 0.000 | 1.0000 |

![K định hướng (giữ số tâm ban đầu)](four_k.png)

## gray_small — Cụm tối thiểu (% pixel)
Ảnh: `images/demo/gray_regions.png`. Cơ sở: `{'space': 'gray', 'use_xy': False, 'xy_weight': 0.25, 'K': 7, 'init_k': 7, 'theta_N': 60, 'theta_S': 80.0, 'theta_c': 0.0, 'L': 2, 'max_iter': 50, 'seed': 0, 'compare': False}`.

| Giá trị | K | init_k | Cụm cuối | Vòng | Hội tụ | SSE | MAE RGB | ARI |
|---:|---:|---:|---:|---:|---|---:|---:|---:|
| 0.05 | 7 | 7 | 7 | 3 | True | 695918 | 0.000 | 1.0000 |
| 0.2 | 7 | 7 | 7 | 3 | True | 695918 | 0.000 | 1.0000 |
| 1.0 | 7 | 7 | 6 | 3 | True | 714618 | 0.220 | 0.9940 |
| 3.0 | 7 | 7 | 6 | 3 | True | 714618 | 0.220 | 0.9940 |

![Cụm tối thiểu (% pixel)](gray_small.png)

## coins_kmeans — K-means với K cố định
Ảnh: `images/demo/coins.png`. Cơ sở: `{'space': 'gray', 'use_xy': False, 'xy_weight': 0.25, 'K': 5, 'init_k': 10, 'theta_N': 63, 'theta_S': 25.0, 'theta_c': 30.0, 'L': 2, 'max_iter': 50, 'seed': 0, 'compare': False}`.

| Giá trị | K | init_k | Cụm cuối | Vòng | Hội tụ | SSE | MAE RGB | ARI |
|---:|---:|---:|---:|---:|---|---:|---:|---:|
| 2 | 2 | 2 | 2 | 7 | None | 20220825 | 0.000 | 1.0000 |
| 4 | 4 | 4 | 4 | 13 | None | 5559006 | 21.512 | 0.4891 |
| 8 | 8 | 8 | 8 | 11 | None | 1653925 | 20.319 | 0.2607 |
| 12 | 12 | 12 | 12 | 15 | None | 770816 | 20.964 | 0.1819 |

![K-means với K cố định](coins_kmeans.png)

## chelsea_xy — Trọng số vị trí XY
Ảnh: `images/demo/chelsea.png`. Cơ sở: `{'space': 'lab', 'use_xy': False, 'xy_weight': 0.25, 'K': 5, 'init_k': 10, 'theta_N': 53, 'theta_S': 25.0, 'theta_c': 30.0, 'L': 2, 'max_iter': 50, 'seed': 0, 'compare': False}`.

| Giá trị | K | init_k | Cụm cuối | Vòng | Hội tụ | SSE | MAE RGB | ARI |
|---:|---:|---:|---:|---:|---|---:|---:|---:|
| 0.0 | 5 | 10 | 4 | 19 | True | 5511126 | 0.000 | 1.0000 |
| 0.15 | 5 | 10 | 4 | 23 | True | 11855352 | 1.952 | 0.8925 |
| 0.4 | 5 | 10 | 10 | 44 | True | 17408260 | 14.657 | 0.1510 |
| 0.8 | 5 | 10 | 10 | 34 | True | 40400091 | 19.391 | 0.0572 |

![Trọng số vị trí XY](chelsea_xy.png)
