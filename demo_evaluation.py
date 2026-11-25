"""Criteria-based conclusions without claiming segmentation accuracy."""
import numpy as np

CRITERIA = [('sse_per_pixel','Giữ đặc trưng (SSE/pixel)'),
            ('mae_rgb_original','Giữ màu hiển thị (MAE RGB)'),
            ('time_s','Thời gian thuật toán (giây)')]


def verdict(a, b, key):
    x, y = a[key], b[key]
    if np.isclose(x,y,rtol=1e-6,atol=1e-9):
        return 'Tương đương ở độ chính xác hiển thị'
    winner = 'ISODATA' if x < y else 'K-means'
    reduction = (max(x,y)-min(x,y))/max(x,y)*100
    amount = '<0,01' if reduction < .01 else f'{reduction:.2f}'
    return f'{winner} thấp hơn {amount}% so với bên còn lại'


def evaluation_rows(rows):
    a, b = rows
    records = []
    limits = ['Chỉ so cùng ảnh, đặc trưng và số tâm; không đo đúng vật thể.',
              'So với ảnh gốc sau dựng màu; không đo ngữ nghĩa, biên hoặc mức liền vùng.',
              'Một lần đo, chưa có trung vị/độ dao động; không suy tốc độ chỉ từ số vòng.']
    for (key,label), limit in zip(CRITERIA,limits):
        records.append({'Tiêu chí':label,'ISODATA':f'{a[key]:.4f}','K-means':f'{b[key]:.4f}',
                        'Nhận xét từ lần chạy này':verdict(a,b,key),'Chưa chứng minh được':limit})
    records.extend([
        {'Tiêu chí':'Điều chỉnh số cụm','ISODATA':'Có loại/tách/gộp','K-means':'Giữ số tâm yêu cầu',
         'Nhận xét từ lần chạy này':'ISODATA linh hoạt; K-means dễ kiểm soát số tâm.',
         'Chưa chứng minh được':'K cuối ISODATA là tối ưu hoặc bằng số vật thể.'},
        {'Tiêu chí':'Chi tiết ít pixel','ISODATA':'Có thể bị loại bởi θN','K-means':'Không có ngưỡng loại cụm nhỏ',
         'Nhận xét từ lần chạy này':'Xem mặt nạ cụm và histogram để xác định chi tiết nào mất.',
         'Chưa chứng minh được':'Nhóm nhỏ là nhiễu hay vật quan trọng; K-means vẫn có thể gộp mất chi tiết.'},
        {'Tiêu chí':'Độ ổn định theo seed','ISODATA':'Chưa đo trong bảng này','K-means':'Chưa đo trong bảng này',
         'Nhận xét từ lần chạy này':'Chưa chọn bên tốt hơn.',
         'Chưa chứng minh được':'Khả năng lặp lại trên nhiều khởi tạo.'},
        {'Tiêu chí':'Đúng đối tượng','ISODATA':'Chưa có nhãn chuẩn','K-means':'Chưa có nhãn chuẩn',
         'Nhận xét từ lần chạy này':'Chưa chọn bên tốt hơn.',
         'Chưa chứng minh được':'Accuracy/IoU/ARI so ground truth.'}])
    return records


def recommendation(rows, goal):
    a,b=rows
    if goal=='Giữ đặc trưng':
        return verdict(a,b,'sse_per_pixel')+'. Ưu tiên bên có SSE/pixel thấp hơn nếu mục tiêu là giảm sai số đặc trưng, với cùng số tâm; đây là lựa chọn cho lần chạy này.'
    if goal=='Giữ màu hiển thị':
        return verdict(a,b,'mae_rgb_original')+'. Ưu tiên bên có MAE RGB thấp hơn nếu mục tiêu là giữ màu ảnh hiển thị. Kết quả có thể khác lựa chọn theo SSE trong Lab.'
    if goal=='Số tâm cố định':
        return 'Ưu tiên K-means khi cần kiểm soát số tâm từ đầu. Trong thí nghiệm hiện tại, K-means nhận K cuối của ISODATA để so cùng mức độ đơn giản; muốn kiểm tra yêu cầu K cố định riêng, dùng khảo sát K-means với K cố định.'
    if goal=='Khảo sát số cụm chưa rõ':
        return 'Ưu tiên khảo sát ISODATA vì có cơ chế tách/gộp và loại nhóm nhỏ. Đổi lại phải chọn nhiều ngưỡng, có thể mất chi tiết nhỏ hoặc dao động; chưa thể gọi số cụm tìm được là tối ưu.'
    return 'Chưa đủ bằng chứng để chọn theo độ đúng đối tượng hoặc độ ổn định. Cần nhãn chuẩn cho đánh giá đối tượng và nhiều seed cho đánh giá ổn định; không thay thế bằng histogram hoặc SSE.'
