"""Run project tools from one entry point: python -m scripts <tool> [arguments]."""
import argparse
import os
from pathlib import Path
import runpy
import sys

TOOLS = {
    'run_isodata': 'Phân cụm một ảnh bằng ISODATA',
    'baseline_kmeans': 'Phân cụm một ảnh bằng K-means',
    'run_batch_isodata': 'Thực nghiệm ISODATA trên tập ảnh',
    'run_batch_kmeans': 'Thực nghiệm K-means trên tập ảnh',
    'run_sensitivity': 'Khảo sát ảnh hưởng tham số',
    'demo_formulas': 'Kiểm chứng các công thức bằng ví dụ số',
    'build_demo_evidence': 'Tạo lại bộ bằng chứng báo cáo 20/11 (ghi đè cùng tên)',
    'build_comparison_evidence': 'Tạo bằng chứng so sánh hai thuật toán',
    'build_upgrade_evidence': 'Tạo bộ thí nghiệm nhiều seed (ghi đè cùng tên)',
    'prepare_demo_images': 'Tải và tạo lại ảnh mẫu',
    'build_report_pdf': 'Tạo lại báo cáo PDF; cần thư viện báo cáo và Arial trên Windows',
}


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, 'reconfigure', None)
        if callable(reconfigure):
            reconfigure(encoding='utf-8')
    parser = argparse.ArgumentParser(description='Các công cụ của BTL ISODATA. Đường dẫn tương đối tính từ thư mục gốc dự án.')
    parser.add_argument('tool', nargs='?', choices=TOOLS)
    raw = list(sys.argv[1:] if argv is None else argv)
    args = parser.parse_args(raw[:1])
    rest = raw[1:]
    if args.tool is None:
        parser.print_help()
        for name, description in TOOLS.items():
            print(f'  {name}: {description}')
        return
    root = Path(__file__).resolve().parents[1]
    old_dir, old_args = Path.cwd(), sys.argv
    try:
        os.chdir(root)
        sys.argv = [f'{args.tool}.py', *rest]
        runpy.run_module(f'scripts.{args.tool}', run_name='__main__')
    finally:
        os.chdir(old_dir)
        sys.argv = old_args


if __name__ == '__main__':
    main()
