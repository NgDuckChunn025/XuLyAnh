"""Paired image comparisons; one seed, no global winner claim."""
import json
from pathlib import Path
import pandas as pd
from demo.demo_backend import decode_image, segment_image
from demo.demo_learning import comparison_rows

ROOT = Path(__file__).resolve().parents[1]
CASES = [('phongcanh','images/phongcanh.jpg','lab'),
         ('coffee','images/demo/coffee.png','lab'),
         ('chelsea','images/demo/chelsea.png','lab'),
         ('coins','images/demo/coins.png','gray'),
         ('four_regions','images/demo/four_regions.png','rgb')]


def main(size=200, init_k=10, output_name='comparison_20261121'):
    out = ROOT/'results'/output_name
    out.mkdir(parents=True, exist_ok=True)
    rows, configs = [], []
    for name, path, space in CASES:
        rgb, _ = decode_image((ROOT/path).read_bytes(), size)
        params = dict(space=space, use_xy=False, xy_weight=.25, K=5, init_k=init_k,
                      theta_N=max(1,int(rgb.shape[0]*rgb.shape[1]*.2/100)),theta_S=25.,theta_c=30.,
                      L=2,max_iter=50,seed=0,compare=True)
        result = segment_image(rgb, **params)
        pair = comparison_rows(name,result)
        for row in pair:
            row.update(width=rgb.shape[1],height=rgb.shape[0],space=space)
        rows.extend(pair)
        configs.append(dict(image=path, size=size, actual_size=[rgb.shape[1],rgb.shape[0]], params=params, kmeans_K=result['k'],
                            kmeans_n_init=1, isodata_tol=.1,kmeans_tol=.0001))
        print(json.dumps(pair),flush=True)
    pd.DataFrame(rows).to_csv(out/'comparison.csv',index=False,encoding='utf-8-sig')
    (out/'configurations.json').write_text(json.dumps(configs,indent=2),encoding='utf-8')
    lines = ['# So sánh ISODATA và K-means theo từng tiêu chí','',
             f'Cùng ảnh xử lý cạnh tối đa {size}, cùng đặc trưng, seed=0, giới hạn 50 vòng. ISODATA: K=5, init_k={init_k}, θS=25, θc=30, L=2, cụm tối thiểu 0,2%. K-means: K bằng số tâm cuối ISODATA, một khởi tạo. Cùng seed không có nghĩa cùng tâm ban đầu. Ảnh nguồn nhỏ hơn cạnh yêu cầu không được phóng lên. Cấu hình đầy đủ trong configurations.json.','',
             'Đây là 5 cặp chạy với một seed. Chưa đủ đánh giá ổn định hoặc tốc độ tổng quát. SSE/pixel và MAE RGB đều nhỏ hơn là ít sai lệch hơn theo tiêu chí tương ứng; không phải độ chính xác đối tượng.','',
             '| Ảnh | Phương pháp | Tâm cuối | SSE/pixel | MAE RGB so ảnh gốc | Giây | Hội tụ |',
             '|---|---|---:|---:|---:|---:|---|']
    for row in rows:
        status='Có' if row['converged'] else ('Không' if row['converged'] is False else 'Không có cờ')
        lines.append(f"| {row['image']} | {row['method']} | {row['centers']} | {row['sse_per_pixel']:.3f} | {row['mae_rgb_original']:.3f} | {row['time_s']:.4f} | {status} |")
    lines += ['', 'MAE RGB đo sau khi dựng ảnh và làm tròn. Với ảnh xám từ ảnh màu, việc mất màu là một phần mục tiêu chuyển xám, không nên dùng MAE RGB để xếp hạng giữa chế độ xám và chế độ màu.',
              '', 'Nhãn tham khảo và định nghĩa chỉ số: [scikit-learn clustering](https://scikit-learn.org/stable/modules/clustering.html). Mã thuật toán được so sánh ở đây là bản NumPy của dự án, không phải estimator sklearn.']
    (out/'RESULTS.md').write_text('\n'.join(lines),encoding='utf-8')


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--size',type=int,default=200)
    parser.add_argument('--init-k',type=int,default=10)
    parser.add_argument('--output-name',default='comparison_20261121')
    args=parser.parse_args()
    main(args.size,args.init_k,args.output_name)
