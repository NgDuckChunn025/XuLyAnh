"""Tái tạo số liệu và ảnh minh họa cho báo cáo 20/11, cùng pipeline web app."""
import hashlib
import json
from pathlib import Path
import platform
import sys
from typing import Any

# Allow IDE Run and direct execution as well as python -m scripts.build_demo_evidence.
ROOT = Path(__file__).resolve().parents[1]
if __package__ in (None, ''):
    sys.path.insert(0, str(ROOT))

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from demo.demo_backend import decode_image, png_bytes
from demo.demo_study import study_image, study_rows, study_archive

OUT=ROOT/'results'/'report_20261120'
CASES=[
    ('landscape_k', 'images/phongcanh.jpg','lab','K định hướng (giữ số tâm ban đầu)',{}),
    ('landscape_linked', 'images/phongcanh.jpg','lab','K và số tâm ban đầu cùng thay đổi',{}),
    ('coffee_merge', 'images/demo/coffee.png','lab','Ngưỡng gộp θc',{}),
    ('coffee_split', 'images/demo/coffee.png','lab','Ngưỡng tách θS',{}),
    ('four_k', 'images/demo/four_regions.png','rgb','K định hướng (giữ số tâm ban đầu)',{}),
    ('gray_small', 'images/demo/gray_regions.png','gray','Cụm tối thiểu (% pixel)',dict(K=7,init_k=7,theta_S=80.,theta_c=0.)),
    ('coins_kmeans', 'images/demo/coins.png','gray','K-means với K cố định',{}),
    ('chelsea_xy', 'images/demo/chelsea.png','lab','Trọng số vị trí XY',{}),
]


def main(output_dir=None):
    OUT = Path(output_dir) if output_dir is not None else ROOT/'results'/'report_20261120'
    OUT.mkdir(parents=True,exist_ok=True)
    evidence: list[dict[str, Any]] = []
    for slug,image_path,space,study,extra in CASES:
        data=(ROOT/image_path).read_bytes()
        rgb,_=decode_image(data,200)
        params=dict(space=space,use_xy=False,xy_weight=.25,K=5,init_k=10,
                    theta_N=max(1,int(rgb.shape[0]*rgb.shape[1]*.002)),theta_S=25.,theta_c=30.,
                    L=2,max_iter=50,seed=0,compare=False)
        params.update(extra)
        runs=study_image(rgb,params,study)
        rows=study_rows(runs)
        record=dict(id=slug,image=image_path,sha256=hashlib.sha256(data).hexdigest(),space=space,
                    size=200,study=study,base=params,rows=rows,
                    configurations=[r['parameters'] for r in runs],
                    events=[r['result']['history']['events'] for r in runs])
        evidence.append(record)
        (OUT/f'{slug}.zip').write_bytes(study_archive(runs, image_path, study, rgb,dict(size=200,sha256=record['sha256'])))
        (OUT/f'{slug}_input.png').write_bytes(png_bytes(rgb))
        fig,axes=plt.subplots(2,2,figsize=(8,6.5), layout='constrained')
        for ax,r in zip(axes.flat,runs):
            v=r['result']
            ax.imshow(v['output']); ax.axis('off')
            state='hội tụ' if v['converged'] else ('hết vòng' if v['converged'] is False else 'K-means')
            ax.set_title(f"Giá trị {r['value']:g} · {v['k']} cụm · {state}\nMAE RGB={r['difference']['rgb_mae']:.2f}; ARI={r['difference']['ari']:.3f}",fontsize=10)
        fig.suptitle(f'{Path(image_path).name} | {study}',fontsize=12)
        fig.savefig(OUT/f'{slug}.png',dpi=140)
        plt.close(fig)
        print(slug, [(r['value'],r['k_final'],r['iterations'],round(r['rgb_mae'],2),r['converged']) for r in rows],flush=True)
    (OUT/'evidence.json').write_text(json.dumps(dict(python=platform.python_version(),numpy=np.__version__,cases=evidence),ensure_ascii=False,indent=2),encoding='utf-8')
    lines=['# Kết quả kiểm chứng cho báo cáo ngày 20/11/2026','','Cùng pipeline Pillow/Lanczos của web app, cạnh tối đa 200, seed=0. Thời gian phụ thuộc máy; chưa đánh giá nhiều seed. ARI so sánh với ca đầu tiên, không phải accuracy.','']
    for c in evidence:
        lines += [f"## {c['id']} — {c['study']}",f"Ảnh: `{c['image']}`. Cơ sở: `{c['base']}`.",'',
                  '| Giá trị | K | init_k | Cụm cuối | Vòng | Hội tụ | SSE | MAE RGB | ARI |',
                  '|---:|---:|---:|---:|---:|---|---:|---:|---:|']
        for r in c['rows']:
            lines.append(f"| {r['value']} | {r['K']} | {r['init_k']} | {r['k_final']} | {r['iterations']} | {r['converged']} | {r['sse']:.0f} | {r['rgb_mae']:.3f} | {r['ari']:.4f} |")
        lines += ['',f"![{c['study']}]({c['id']}.png)",'']
    (OUT/'RESULTS.md').write_text('\n'.join(lines),encoding='utf-8')


if __name__=='__main__':
    main()
