"""Build public summaries locally from the private teaching file."""
import pandas as pd
from pathlib import Path

BANDS = ['18–24','25–34','35–44','45–54','55–64','65+']
ED = ['Less than Secondary School','Secondary School','Some HE','Bachelors Degree','Masters or higher']

def build(path):
    raw = pd.read_csv(path)
    assert not raw.duplicated(['ID','Person_ID']).any()
    assert raw.Female.isin([0,1]).all()
    d = raw.loc[raw.Age.ge(18) & raw.INC.notna()].copy()
    d['Highest Ed'] = d['Highest Ed'].str.strip()
    assert d['Highest Ed'].isin(ED).all() and d.INC.ge(0).all()
    d['Age band'] = pd.cut(d.Age,[17,24,34,44,54,64,float('inf')],labels=BANDS)
    d['Education'] = pd.Categorical(d['Highest Ed'], ED, ordered=True)
    d['Group'] = d.Female.map({0:'Female',1:'Male'})
    frames = []
    for scope, sample in [('All recorded',d),('Positive only',d[d.INC.gt(0)])]:
        for keys in [[],['Age band'],['Education'],['Age band','Education']]:
            s = sample.groupby(keys+['Group'],observed=True).INC.agg(
                People='size', Median='median', Q1=lambda x:x.quantile(.25),
                Q3=lambda x:x.quantile(.75)).reset_index()
            for k in ['Age band','Education']:
                if k not in keys:
                    s[k]='All'
            # Release both groups together or neither.
            keep = s.groupby(['Age band','Education'], observed=True).People.transform('min').ge(30)
            frames.append(s[keep].assign(Scope=scope))
    return pd.concat(frames,ignore_index=True)

if __name__ == '__main__':
    import sys
    build(sys.argv[1]).to_csv(Path(__file__).parent/'data'/'summary.csv',index=False)
