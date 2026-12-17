"""Parse nine NYISO interconnection-queue snapshots (Jul-2023..Oct-2026) into one long table:
snap, q, name, status (Active/Withdrawn/In service), tech, mw, ir, zone, stage (NYISO 'S' LFIP status), cod (proposed COD, decimal year).
Six of the files are Internet Archive copies of nyiso.com; COD is self-reported and often stale."""
import sys, pandas as pd, re, datetime as dt
# usage: build_queue_panel.py RAW_DIR  (RAW_DIR holds the Internet Archive files and monthly NYISO-queue_YYYY-MM.xlsx files)
U=sys.argv[1].rstrip('/')+'/'
# Keys are DATA dates (latest 'Last Updated' in each file), not Internet Archive capture dates. The Archive's
# 17-Dec-2024 capture is a stale copy of the 30-Jun-2024 file, so it is not used.
files={'2023-06':U+'nyiso_queue_20230706.xlsx','2023-10':U+'nyiso_queue_20231102.xlsx','2024-04':U+'nyiso_queue_20240418.xlsx','2024-06':U+'nyiso_queue_20240613.xlsx','2024-09':U+'nyiso_queue_20240916.xlsx'}
# Monthly NYISO files from May-2025 on, saved as NYISO-queue_YYYY-MM.xlsx (YYYY-MM = data date; one file per month).
import glob, os
for g in sorted(glob.glob(U+'NYISO-queue_*.xlsx')):
    files[os.path.basename(g)[12:19]]=g
def qn(v):
    s=str(v).strip().upper()
    try: return str(int(float(s)))
    except: return s
def yr(v):
    if isinstance(v,(dt.datetime,dt.date,pd.Timestamp)): return v.year+(v.month-1)/12
    m=re.match(r'(\d{1,2})/\d*/?(\d{4})',str(v))
    if m: return int(m.group(2))+(int(m.group(1))-1)/12
    m=re.search(r'(\d{4})',str(v)); return float(m.group(1)) if m else None
rows=[]
for k,f in files.items():
    for sh,stat in [('Interconnection Queue','Active'),(' Cluster Projects','Active'),('Withdrawn','Withdrawn'),('Cluster Projects-Withdrawn','Withdrawn'),('In Service','In service')]:
        try: d=pd.read_excel(f,sheet_name=sh,header=None)
        except Exception: continue
        h=d.index[d[0].astype(str).str.startswith('Queue')][0]
        hdr=[str(c) for c in d.iloc[h]]
        ci=next((i for i,c in enumerate(hdr) if 'Proposed COD' in c),None)
        ti=next(i for i,c in enumerate(hdr) if c.startswith('Type'))
        zi=next((i for i,c in enumerate(hdr) if c.strip() in ('Z','NYISO Zone')),None)
        si=next((i for i,c in enumerate(hdr) if c.strip() in ('S','Project Status #')),None)
        d=d.iloc[h+1:]
        for _,r in d.iterrows():
            q=r[0]
            if pd.isna(q) or not re.match(r'^C?\d',str(q).strip().upper()): continue
            rows.append(dict(snap=k,q=qn(q),name=r[2],status=stat,tech=r[ti],mw=r[4],ir=r[3],zone=r[zi] if zi is not None else None,stage=str(r[si]).strip() if (si is not None and pd.notna(r[si])) else None,cod=yr(r[ci]) if (ci is not None and stat=='Active') else None))
p=pd.DataFrame(rows); p.to_csv('data/nyiso_queue_panel_2023_2026.csv',index=False)
#print(p.groupby(['snap','status']).size().unstack())
#print(p[(p.snap=='2023-11')].tech.value_counts().head(12))
