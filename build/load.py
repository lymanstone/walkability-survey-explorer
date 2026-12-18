import pandas as pd, csv, re, json, zipfile, io, os
HERE=os.path.dirname(os.path.abspath(__file__))
CSV=os.path.join(HERE,'..','..','20261218092435-SurveyExport.csv')
ZIP=os.path.join(HERE,'..','..','SpssExport-1797603908.zip')
def load():
    df=pd.read_csv(CSV,encoding='utf-8-sig')
    names=[]
    for l in zipfile.ZipFile(ZIP).read('spss.sps').decode('utf-8-sig').split('VARIABLE LABELS')[1].split('VALUE LABELS')[0].splitlines():
        m=re.match(r'\s+(\w+)\s+"([^:"]*)',l)
        if m: names.append((m.group(1),m.group(2)))
    rows=list(csv.reader(io.StringIO(zipfile.ZipFile(ZIP).read('spss.txt').decode('utf-8-sig'))))
    sp=pd.DataFrame([r[:len(names)] for r in rows],columns=[n for n,_ in names])
    labels=dict(names)
    return df,sp,labels
