"""Repeated, reproducible comparisons with optional synthetic ground truth."""
import time
import numpy as np
import pandas as pd
import streamlit as st
from sklearn.metrics import adjusted_rand_score
from demo.demo_backend import segment_image, png_bytes
from core.kmeans import kmeans
from core.utils import image_to_features, features_to_image


CASES = ['Bốn vùng màu', 'Bốn vùng có nhiễu', 'Vùng nhỏ', 'Chuyển màu liên tục']


def make_case(name, size=160):
    y,x = np.indices((size,size))
    truth = (y>=size//2).astype(int)*2+(x>=size//2)
    colors = np.array([[210,45,45],[45,170,65],[45,75,210],[225,205,55]])
    image = colors[truth]
    if name == 'Bốn vùng có nhiễu':
        image = image + np.random.default_rng(123).normal(0,25,image.shape)
    elif name == 'Vùng nhỏ':
        truth = np.zeros((size,size),dtype=int)
        truth[size//3:size//3+max(2,size//12), size//3:size//3+max(2,size//12)] = 1
        image = colors[truth]
    elif name == 'Chuyển màu liên tục':
        image = np.repeat(np.linspace([30,60,180],[230,210,50],size)[None,:,:],size,axis=0)
        truth = None
    return np.clip(image,0,255).astype(np.uint8), truth


def run_trial(rgb, params, seed, mode, truth=None, reverse=False):
    options = {**params,'seed':seed,'compare':False}
    X = image_to_features(rgb,params['space'],params['use_xy'],params['xy_weight'])
    def run_k(k):
        start = time.perf_counter()
        labels,centers,hist,iterations = kmeans(X,k,n_init=1,max_iter=params['max_iter'],seed=seed)
        elapsed = time.perf_counter()-start
        return labels,centers,hist,iterations,elapsed
    km = None
    if mode=='Cùng số tâm ban đầu' and reverse:
        km = run_k(params['init_k'])
    iso = segment_image(rgb,**options)
    if km is None:
        km = run_k(iso['k'] if mode=='Cùng số tâm cuối' else params['init_k'])
    labels,centers,hist,iterations,elapsed = km
    images = [iso['output'],features_to_image(labels,centers,rgb.shape[:2],params['space'])]
    rows = []
    for method, lab, output, k, sse, duration, niter, converged in [
        ('ISODATA',iso['labels'],images[0],iso['k'],iso['sse'],iso['elapsed'],iso['iterations'],iso['converged']),
        ('K-means',labels,images[1],len(centers),float(hist['sse'][-1]),elapsed,iterations,None)]:
        rows.append(dict(method=method,seed=seed,mode=mode,centers=k,occupied=len(np.unique(lab)),
                         sse_per_pixel=sse/len(X),mae_rgb=float(np.abs(output.astype(float)-rgb).mean()),
                         time_s=duration,iterations=niter,converged=converged,
                         tolerance=.1 if method=='ISODATA' else .0001,n_init=1,initialization='kmeans++',
                         hit_iteration_limit=niter>=params['max_iter'],
                         ari_truth=None if truth is None else adjusted_rand_score(truth.ravel(),lab),
                         pixels=len(X),**{k:v for k,v in params.items() if k not in ('seed','compare')}))
    return rows, [iso['labels'],labels], images


def summarize(rows):
    table = pd.DataFrame(rows)
    metrics = ['centers','sse_per_pixel','mae_rgb','time_s','ari_truth']
    result = table.groupby('method')[metrics].agg(['mean','std']).reset_index()
    result.columns = ['method']+[f'{metric}_{stat}' for metric in metrics for stat in ('mean','std')]
    return result


def render_experiments(rgb,params,signature,min_percent):
    with st.expander('Thí nghiệm nhiều seed và ảnh kiểm chứng'):
        source = st.selectbox('Dữ liệu thí nghiệm',['Ảnh đang chọn']+CASES,key='exp_source')
        mode = st.radio('Mục đích so sánh',['Cùng số tâm cuối','Cùng số tâm ban đầu'],key='exp_mode',horizontal=True)
        repeats = st.select_slider('Số lần chạy',options=[3,5,10],value=5,key='exp_repeats')
        image,truth = (rgb,None) if source=='Ảnh đang chọn' else make_case(source)
        settings = {**params,'theta_N':max(1,int(image.shape[0]*image.shape[1]*min_percent/100))}
        st.caption(f"Ảnh {image.shape[1]} × {image.shape[0]} · seed {params['seed']}…{params['seed']+repeats-1}. Mỗi thuật toán chạy một khởi tạo/seed. Dữ liệu và tham số giữ nguyên giữa các seed.")
        if source!='Ảnh đang chọn':
            st.image(image,width='content',alt='Ảnh kiểm chứng được sinh với cấu hình cố định')
            prompts = {'Bốn vùng màu':'Kiểm tra có khôi phục đúng bốn vùng màu không.',
                       'Bốn vùng có nhiễu':'Kiểm tra nhiễu có làm tách một vùng thành nhiều cụm không.',
                       'Vùng nhỏ':'Tăng ngưỡng cụm tối thiểu để quan sát vùng nhỏ có bị mất không.',
                       'Chuyển màu liên tục':'Không có số vùng đúng duy nhất: quan sát cách chia dải màu khi thay ngưỡng.'}
            st.info(prompts[source])
            st.download_button('Tải ảnh kiểm chứng',png_bytes(image),'anh_kiem_chung.png','image/png',key='exp_image')
        st.caption('Cùng số tâm cuối: K-means dùng K cuối của ISODATA ở từng seed. Cùng số tâm ban đầu: cùng k-means++ và seed, ISODATA được tách/gộp còn K-means giữ K. Hai chế độ trả lời hai câu hỏi khác nhau.')
        st.caption('Điều kiện dừng hiện tại: ISODATA tol=0,1 và hai vòng yên tĩnh; K-means tol=0,0001. Cùng giới hạn vòng không có nghĩa cùng lượng tính toán hoặc cùng tiêu chuẩn dừng.')
        key = (signature,source,mode,repeats)
        if st.button('Chạy thí nghiệm',key='exp_run'):
            rows,baseline = [],None
            progress = st.progress(0,text='Đang chạy các seed…')
            try:
                for i in range(repeats):
                    pair,labels,outputs = run_trial(image,settings,params['seed']+i,mode,truth,reverse=bool(i%2))
                    if baseline is None:
                        baseline = [a.copy() for a in labels]
                    for row,lab,reference in zip(pair,labels,baseline):
                        row['ari_first_seed'] = adjusted_rand_score(reference,lab)
                        row['source'] = source
                    rows.extend(pair)
                    progress.progress((i+1)/repeats,text=f'Đã chạy {i+1}/{repeats} seed')
                st.session_state.exp_result = (rows,outputs)
                st.session_state.exp_key = key
            except ValueError as exc:
                st.error(str(exc))
        if st.session_state.get('exp_key') != key:
            return
        rows,outputs = st.session_state.exp_result
        table = pd.DataFrame(rows)
        summary = summarize(rows)
        names = {'method':'Thuật toán','centers':'Số tâm','sse_per_pixel':'SSE/pixel','mae_rgb':'MAE RGB','time_s':'Giây','ari_truth':'ARI nhãn chuẩn'}
        summary = summary.rename(columns={f'{k}_{stat}':f'{v} · {label}' for k,v in names.items() for stat,label in [('mean','TB'),('std','ĐLC')]})
        st.dataframe(summary.rename(columns=names),hide_index=True,alt='Trung bình và độ lệch chuẩn qua nhiều seed')
        st.line_chart(table,x='seed',y='sse_per_pixel',color='method',alt='Sai số từng seed của hai thuật toán')
        stability = table[table['seed']!=params['seed']].groupby('method')['ari_first_seed'].agg(['mean','min'])
        st.table(stability.rename(columns={'mean':'ARI trung bình','min':'ARI thấp nhất'}).rename_axis('Thuật toán'),alt='Độ nhất quán nhãn so với seed đầu, đã loại tự so sánh')
        st.caption('ARI so seed đầu đo tính nhất quán, không đo đúng đối tượng. ARI nhãn chuẩn chỉ có ở ảnh tổng hợp có vùng được định nghĩa trước. ARI càng gần 1 càng giống; 0 gần mức ngẫu nhiên; có thể âm. ĐLC càng nhỏ càng ít biến động trong các seed đã thử.')
        if table['hit_iteration_limit'].any():
            st.warning('Có lần chạm giới hạn vòng. Tăng số vòng trước khi kết luận chất lượng kém là đặc tính của thuật toán.')
        a,b = st.columns(2)
        for col,picture,title in zip((a,b),outputs,('ISODATA','K-means')):
            col.image(picture,width='content',caption=f'{title} · seed cuối {params["seed"]+repeats-1}',alt=f'Kết quả {title} ở seed cuối')
        st.caption('Thời gian chỉ đo lõi thuật toán, vẫn chịu ảnh hưởng tải máy. Cùng số tâm cuối bắt buộc chạy ISODATA trước; chế độ cùng số tâm ban đầu luân phiên thứ tự chạy. Không kết luận thắng chung từ một chỉ số; SSE cũng phụ thuộc số cụm.')
        st.download_button('Tải toàn bộ thí nghiệm CSV',table.to_csv(index=False).encode('utf-8-sig'),'thi_nghiem_nhieu_seed.csv','text/csv',key='exp_csv')
