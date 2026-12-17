"""Create a standalone HTML reading copy without the R toolchain."""
import re
import io
import markdown2
import matplotlib.pyplot as plt
plt.rcParams["svg.fonttype"] = "none"
import pandas as pd
from prepare import BANDS, ED

df = pd.read_csv('data/summary.csv')
d = df[df.Scope=='All recorded']
palette = ['#00796b','#b84a22']
def plot(tag):
    fig,ax = plt.subplots(figsize=(10,3 if tag=='spread' else 4.6), layout='constrained')
    ax.spines[:].set_visible(False)
    ax.set_axisbelow(True)
    ax.tick_params(length=0,pad=8)
    if tag=='cross':
        a = d.pivot(index=['Education','Age band'],columns='Group',values='Median')
        gaps = (a.Female-a.Male).unstack().reindex(index=ED[::-1],columns=BANDS)
        ax.imshow(gaps,aspect='auto',cmap='BuGn',vmin=-4000,vmax=32000)
        for i,row in enumerate(gaps.values):
            for j,v in enumerate(row):
                ax.text(j,i,'Omitted' if pd.isna(v) else f'£{v:,.0f}',ha='center',va='center',color='white' if v>16500 else '#123144')
        ax.set_facecolor('#eee')
        ax.set_xticks(range(6),BANDS)
        ax.set_yticks(range(5),ED[::-1])
    else:
        for i,(group,c) in enumerate(zip(['Female','Male'],palette)):
            x = d[d.Group==group]
            if tag=='spread':
                r=x[(x.Education=='All')&(x['Age band']=='All')].iloc[0]
                ax.hlines(1-i,r.Q1,r.Q3,color=c,lw=9,alpha=.35)
                ax.scatter(r.Median,1-i,color=c,s=110)
                ax.set(yticks=[0,1],yticklabels=['Male','Female'],ylim=(-.5,1.5))
            elif tag=='age':
                v=x[x.Education=='All'].set_index('Age band').loc[BANDS,'Median']
                ax.plot(BANDS,v,color=c,lw=2.5,marker=['o','s'][i],label=group)
            else:
                v=x[x['Age band']=='All'].set_index('Education').loc[ED,'Median']
                ax.scatter(v,ED,color=c,s=85,marker=['o','s'][i],label=group)
        axis = ax.yaxis if tag=='age' else ax.xaxis
        axis.set_major_formatter('£{x:,.0f}')
        axis.grid(color='#dbe6eb')
        if tag=='age':
            ax.set_ylim(bottom=0)
        else:
            ax.set_xlim(left=0)
        if tag!='spread':
            ax.legend(frameon=False,loc='upper left')
    buf=io.StringIO()
    fig.savefig(buf,format='svg')
    plt.close(fig)
    return '<svg'+buf.getvalue().split('<svg',1)[1]

def replace(match):
    chunk=match[0]
    if 'label: setup' in chunk:
        return ''
    if 'fig-' not in chunk:
        a=df[(df.Education=='All')&(df['Age band']=='All')]
        return a[['Scope','Group','People','Median']].to_html(index=False,border=0, formatters={'Median':'£{:,.0f}'.format})
    tag=re.search('label: fig-(\\w+)',chunk)[1]
    caption=re.search('fig-cap: "(.+)"',chunk)[1]
    return '<div class="figure">'+plot(tag)+'<p>'+caption+'</p></div>'

body=open('income.qmd').read().split('---\n',2)[2]
body=re.sub(r'```\{r\}.*?```',replace,body,flags=re.S)
open('index.html','w').write('''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>When does the income gap widen?</title>
<style>body{margin:auto;max-width:860px;padding:5%;font:18px/1.65 system-ui;color:#16334a}header{background:#10354a;color:white;padding:5%;border-top:7px solid #29b69d}h1{font: bold clamp(34px,5vw,56px)/1.1 Georgia}h2{margin-top:2em;border-top:1px solid #bedbd9;padding-top:1em;color:#00665a}svg{width:100%;height:auto;min-width:580px}.figure{overflow:auto;font-size:15px;color:#456}table{width:100%;font-size:90%;text-align:right;border-collapse:collapse}td,th{padding:8px;border-bottom:1px solid #ccd}a{color:teal}</style>
<header>ENGLAND &nbsp; / &nbsp; 2021 &nbsp; • &nbsp; MODIFIED HOUSEHOLD SAMPLE<h1>When does the income gap widen?</h1>John Bernard Conteh &nbsp; · &nbsp; Data Science</header>'''+markdown2.markdown(body)+'<footer>Reading copy generated with Python from the Quarto narrative and grouped summaries.</footer></html>')
