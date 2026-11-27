"""Tải ảnh mẫu scikit-image có nguồn và SHA256; tạo ảnh kiểm chứng bằng NumPy."""
import hashlib
import json
from pathlib import Path
from io import BytesIO

import numpy as np
import requests
from PIL import Image
from core.utils import make_synthetic_image

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT/'images'/'demo'
SOURCES = [
    ('coffee.png', 'Cốc cà phê', 'Rachel Michetti / Pikolo Espresso Bar', 'CC0',
     'cc02f8ca188b167c775a7101b5d767d1e71792cf762c33d6fa15a4599b5a8de7',
     'Màu nâu, trắng, đỏ; dùng khảo sát ngưỡng gộp và K khởi tạo.'),
    ('chelsea.png', 'Mèo Chelsea', 'Stefan van der Walt', 'CC0',
     '596aa1e7cb875eb79f437e310381d26b338a81c2da23439704a73c4651e8c4bb',
     'Kết cấu lông và màu gần nhau; cho thấy giới hạn của phân cụm màu.'),
    ('coins.png', 'Đồng xu', 'Brooklyn Museum Collection qua scikit-image', 'No known copyright restrictions (theo scikit-image)',
     'f8d773fc9cfa6f4d8e5942dc34d0a0788fcaed2a4fefbbed0aef5398d7ef4cba',
     'Ảnh xám có nền và đồng xu cùng mức sáng; không coi mỗi cụm là một đồng xu.'),
]


def main():
    DEST.mkdir(parents=True, exist_ok=True)
    records = []
    for filename, title, author, license_name, expected, purpose in SOURCES:
        target = DEST/filename
        source = f'https://raw.githubusercontent.com/scikit-image/scikit-image/v0.25.2/skimage/data/{filename}'
        if target.exists() and hashlib.sha256(target.read_bytes()).hexdigest()==expected:
            content = target.read_bytes()
        else:
            response = requests.get(source, timeout=45)
            if response.status_code == 404:
                source = f'https://raw.githubusercontent.com/scikit-image/scikit-image/v0.19.3/skimage/data/{filename}'
                response = requests.get(source, timeout=45)
            response.raise_for_status()
            content = response.content
            if hashlib.sha256(content).hexdigest() != expected:
                raise ValueError(f'SHA256 không khớp nguồn chính thức: {filename}')
            Image.open(BytesIO(content)).verify()
            target.write_bytes(content)
        records.append(dict(file=filename, title=title, author=author, license=license_name,
                            url=source, documentation=f'https://scikit-image.org/docs/stable/api/skimage.data.html#skimage.data.{Path(filename).stem}',
                            sha256=expected, purpose=purpose, accessed='2026-11-19'))
        print('Verified', filename, flush=True)
    Image.fromarray(make_synthetic_image(240, seed=0)).save(DEST/'four_regions.png')
    # Sáu dải xám rộng bằng nhau + ô sáng 1% diện tích để học về theta_N.
    gray = np.repeat(np.array([25, 60, 95, 130, 165, 200], dtype=np.uint8), 40)
    rgb = np.repeat(np.tile(gray, (180, 1))[..., None], 3, axis=2)
    rgb[12:32, 12:32] = 250
    Image.fromarray(rgb).save(DEST/'gray_regions.png')
    for filename, title, purpose in [
        ('four_regions.png', 'Bốn vùng màu có nhiễu', 'Dữ liệu tổng hợp có bốn vùng đã biết; minh họa số cụm cuối ổn định.'),
        ('gray_regions.png', 'Sáu dải xám và ô sáng nhỏ', 'Dữ liệu tổng hợp; minh họa mất chi tiết nhỏ khi tăng theta_N.')]:
        records.append(dict(file=filename, title=title, author='Tạo bằng mã NumPy của dự án',
                            license='Dữ liệu tổng hợp của dự án', url='', documentation='prepare_demo_images.py',
                            sha256=hashlib.sha256((DEST/filename).read_bytes()).hexdigest(), purpose=purpose, accessed='2026-11-19'))
    (DEST/'sources.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf-8')
    lines=['# Nguồn ảnh demo bổ sung', '', 'Ảnh được lưu offline ngày 19/11/2026. Ba ảnh thực có SHA256 đối chiếu registry scikit-image v0.25.2.', '']
    for r in records:
        lines += [f"## {r['title']}", f"- File: `{r['file']}`", f"- Tác giả/nguồn: {r['author']}",
                  f"- Ghi nhận quyền sử dụng: {r['license']}", f"- Mục đích: {r['purpose']}",
                  f"- Tài liệu: {r['documentation']}", f"- URL tải: {r['url'] or 'Tạo bằng prepare_demo_images.py'}", '']
    (DEST/'SOURCES.md').write_text('\n'.join(lines),encoding='utf-8')


if __name__ == '__main__':
    main()
