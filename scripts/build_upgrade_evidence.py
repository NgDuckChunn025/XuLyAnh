"""Generate reproducible evidence for the synthetic cases (five seeds)."""
from pathlib import Path
import pandas as pd
from sklearn.metrics import adjusted_rand_score
from demo.demo_experiments import CASES,make_case,run_trial,summarize
from demo.demo_backend import png_bytes


def main():
    target=Path('results/upgrade_20261124')
    target.mkdir(parents=True,exist_ok=True)
    all_rows=[]
    for case_index,case in enumerate(CASES):
        rgb,truth=make_case(case)
        (target/f'case_{case_index}.png').write_bytes(png_bytes(rgb))
        params=dict(space='rgb',use_xy=False,xy_weight=.25,K=4,init_k=4,theta_N=51,
                    theta_S=25.,theta_c=30.,L=2,max_iter=30,seed=0)
        for mode in ['Cùng số tâm cuối','Cùng số tâm ban đầu']:
            baseline=None
            for seed in range(5):
                rows,labels,_=run_trial(rgb,params,seed,mode,truth,reverse=bool(seed%2))
                if baseline is None: baseline=[a.copy() for a in labels]
                for row,lab,ref in zip(rows,labels,baseline):
                    row.update(source=case,ari_first_seed=adjusted_rand_score(ref,lab))
                all_rows.extend(rows)
            print(f'Completed case {case_index}, mode {mode!a}',flush=True)
    table=pd.DataFrame(all_rows)
    table.to_csv(target/'trials.csv',index=False,encoding='utf-8-sig')
    summaries=[]
    for _,group in table.groupby(['source','mode']):
        frame=summarize(group.to_dict('records'))
        frame['source']=group['source'].iloc[0]
        frame['mode']=group['mode'].iloc[0]
        summaries.append(frame)
    pd.concat(summaries).to_csv(target/'summary.csv',index=False,encoding='utf-8-sig')


if __name__=='__main__': main()
