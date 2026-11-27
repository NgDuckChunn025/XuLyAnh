"""Khảo sát có kiểm soát, dùng chung cho app và báo cáo; không thay lõi ISODATA."""
from io import BytesIO
import json
import time
import zipfile

import numpy as np
from sklearn.metrics import adjusted_rand_score

from demo.demo_backend import segment_image, png_bytes
from core.kmeans import kmeans
from core.utils import image_to_features, features_to_image

STUDIES = {
    'K định hướng (giữ số tâm ban đầu)': ('K', [3, 5, 7, 9]),
    'K và số tâm ban đầu cùng thay đổi': ('linked_k', [2, 4, 8, 12]),
    'Ngưỡng tách θS': ('theta_S', [10., 20., 35., 60.]),
    'Ngưỡng gộp θc': ('theta_c', [10., 25., 45., 70.]),
    'Cụm tối thiểu (% pixel)': ('min_percent', [.05, .2, 1., 3.]),
    'Trọng số vị trí XY': ('xy_weight', [0., .15, .4, .8]),
    'Số vòng tối đa': ('max_iter', [10, 30, 50, 100]),
    'K-means với K cố định': ('kmeans_k', [2, 4, 8, 12]),
}


def difference_metrics(reference, candidate):
    a, b = reference['output'], candidate['output']
    if a.shape != b.shape:
        raise ValueError('Chỉ so sánh các kết quả có cùng kích thước ảnh.')
    return dict(rgb_mae=float(np.abs(a.astype(float)-b.astype(float)).mean()),
                changed_pixels_pct=float(np.any(a != b, axis=2).mean()*100),
                ari=float(adjusted_rand_score(reference['labels'], candidate['labels'])))


def study_image(rgb, base_params, study_name):
    key, values = STUDIES[study_name]
    runs = []
    for value in values:
        params = {**base_params, 'compare': False}
        if key == 'linked_k':
            params.update(K=value, init_k=value)
        elif key == 'min_percent':
            params['theta_N'] = max(1, int(rgb.shape[0]*rgb.shape[1]*value/100))
        elif key == 'xy_weight':
            params.update(use_xy=True, xy_weight=value)
        elif key != 'kmeans_k':
            params[key] = value
        if key == 'kmeans_k':
            params.update(K=value, init_k=value)
            X = image_to_features(rgb, params['space'], params['use_xy'], params['xy_weight'])
            if value > len(X):
                raise ValueError('Ảnh quá ít pixel để khảo sát số tâm này.')
            start = time.perf_counter()
            labels, centers, hist, n_it = kmeans(X, value, n_init=1, max_iter=params['max_iter'], seed=params['seed'])
            result = dict(output=features_to_image(labels, centers, rgb.shape[:2], params['space']),
                          labels=labels, k=len(centers), occupied=len(np.unique(labels)),
                          iterations=n_it, sse=float(hist['sse'][-1]), elapsed=time.perf_counter()-start,
                          converged=None, history=dict(events=[]))
        else:
            result = segment_image(rgb, **params)
        runs.append(dict(value=value, parameters=params, result=result))
    for run in runs:
        run['difference'] = difference_metrics(runs[0]['result'], run['result'])
    return runs


def study_rows(runs):
    return [dict(value=r['value'], K=r['parameters']['K'], init_k=r['parameters']['init_k'],
                 theta_N=r['parameters']['theta_N'], k_final=r['result']['k'], occupied=r['result']['occupied'],
                 iterations=r['result']['iterations'], converged=r['result']['converged'],
                 sse=r['result']['sse'], time_s=r['result']['elapsed'], **r['difference']) for r in runs]


def study_archive(runs, image_name, study_name, original, metadata=None):
    buf = BytesIO()
    with zipfile.ZipFile(buf, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('input_processed.png', png_bytes(original))
        for i, run in enumerate(runs):
            z.writestr(f'case_{i+1}.png', png_bytes(run['result']['output']))
        report = dict(image=image_name, study=study_name, metadata=metadata or {},
                      rows=study_rows(runs), configurations=[r['parameters'] for r in runs],
                      events=[r['result']['history']['events'] for r in runs],
                      comparison_reference='case_1; ARI compares partitions, not accuracy against ground truth')
        z.writestr('report.json', json.dumps(report, ensure_ascii=False, indent=2))
    return buf.getvalue()
