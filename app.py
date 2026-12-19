"""England Income Explorer. Run with python -m streamlit run app.py."""
from pathlib import Path
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="England Income Explorer | John Bernard Conteh",
                   page_icon="📊", layout="wide", initial_sidebar_state="expanded")
GITHUB_URL = "https://github.com/JohnBernardConteh/england-income-explorer"
LINKEDIN_URL = "www.linkedin.com/in/john-bernard-conteh-b23b83138"
AGES = ["18–24","25–34","35–44","45–54","55–64","65+"]
ED = ["Less than Secondary School","Secondary School","Some HE","Bachelors Degree","Masters or higher"]
ORDER = {"Age band": AGES, "Education": ED}
COLOURS = {"Female":"#00796B","Male":"#BC5428"}
PAGES = ["🏠 Project Overview","📋 Data Overview","📈 Income Analysis",
         "🔍 Interactive Explorer","💡 Key Findings","👤 About the Project"]

st.html("""
<style>
[data-testid="stSidebar"] {background:#102a43;color:white}
[data-testid="stSidebar"] hr {border-color:#36516b;margin:5px 0}
[data-testid="stSidebar"] .brand {font-size:22px;font-weight:750;color:white}
[data-testid="stSidebar"] .meta {font-size:14px;color:#c4d6e6;line-height:1.65}
[data-testid="stSidebar"] .label {font-size:12px;color:#abc4d7;letter-spacing:1.6px;font-weight:700}
.st-key-navigation [data-testid="stButton"] {margin:0!important;padding:2px 0}
.st-key-navigation button {
  display:flex!important;justify-content:flex-start!important;align-items:center;
  width:100%;min-height:42px!important;padding:8px 14px!important;
  text-align:left!important;color:white!important;background:transparent;
  border:1px solid transparent!important;border-radius:9px;box-shadow:none;
}
.st-key-navigation button div,.st-key-navigation button p {
  width:100%!important;text-align:left!important;justify-content:flex-start!important;
  margin:0!important;color:white!important;font-size:15px;line-height:1.4;
}
.st-key-navigation button:hover {background:#264660}
.st-key-navigation button[kind="primary"] {background:#00796b!important}
.st-key-navigation button:focus-visible {outline:2px solid #ffe393;outline-offset:-3px}
.banner {background:linear-gradient(115deg,#102a43,#006b72);border-radius:16px;padding:28px;color:white}
.banner h1 {color:white;font-size:clamp(25px,3vw,36px);padding:0 0 10px}
.banner p {color:#e0f3f3;margin:0}
[data-testid="stMetric"] {background:white;color:#102a43;padding:16px;border-left:4px solid #00897b;border-radius:12px}
[data-testid="stMetric"] * {color:#102a43}
.note {padding:18px;background:#e3f5f0;color:#173c39;border-left:5px solid #00796b;border-radius:10px}
.foot {text-align:center;color:#536b81;font-size:14px;line-height:1.85;padding:24px 0;border-top:1px solid #c8d6df;margin-top:28px}
</style>
""")

def navigate(i):
    if st.session_state.page != i:
        st.session_state.page = i
        st.session_state.jump = True

st.session_state.setdefault("page", 0)
page = st.session_state.page
with st.sidebar:
    st.html('<div class="brand">📊 Income Explorer</div><div class="meta">England household data<br>2021 modified census sample</div>')
    st.divider()
    st.html('<div class="label">NAVIGATION</div>')
    with st.container(key="navigation", gap=None):
        for i, name in enumerate(PAGES):
            st.button(name, key=f"nav{i}", type="primary" if page == i else "secondary",
                      width="stretch", on_click=navigate, args=(i,))
    st.divider()
    st.html("""<div class="label">DEVELOPED BY</div><div class="meta"><b>John Bernard Conteh</b><br>
    MSc Artificial Intelligence<br>University of Wolverhampton<br>Commonwealth Shared Scholar 2025/26</div>""")
    st.divider()
    st.html('<div class="label">TECHNOLOGIES</div><div class="meta">Python · R · Pandas · Plotly<br>Streamlit · Quarto · ggplot2</div>')
    for label,url in [("GitHub repository",GITHUB_URL),("LinkedIn profile",LINKEDIN_URL)]:
        if url:
            st.link_button(label,url,width="stretch")

# Scroll the main content once per page change. Filter changes preserve position.
if st.session_state.pop("jump", False):
    st.html(f"""<script>
    requestAnimationFrame(() => {{
        const main = document.querySelector('[data-testid="stMain"]') || document.querySelector('main');
        if (main) main.scrollTo({{top:0,behavior:'instant'}});
        window.scrollTo({{top:0,behavior:'instant'}});
    }});
    // Destination {page}
    </script>""", unsafe_allow_javascript=True)

path = Path(__file__).parent / "data" / "summary.csv"
if not path.exists():
    st.error("Place summary.csv inside the data folder next to app.py.")
    st.stop()
df = pd.read_csv(path)
if not {"Scope","Group","Age band","Education","Median","People","Q1","Q3"} <= set(df):
    st.error("The summary file has unexpected column names.")
    st.stop()
base = df[df.Scope == "All recorded"]

def header(title, description):
    st.html(f'<div class="banner"><h1>{title}</h1><p>{description}</p></div>')

def note(message):
    st.html(f'<div class="note"><b>💡 Analytical insight</b><br>{message}</div>')

def metrics(*items):
    for col,(title,value) in zip(st.columns(len(items)),items):
        col.metric(title,value)

def show(fig,height=455):
    fig.update_layout(template="plotly_white",height=height,margin=dict(t=90,l=30,r=30,b=55),
                      legend=dict(orientation="h",y=1.02,yanchor="bottom"),
                      font=dict(color="#102a43"),paper_bgcolor="white",plot_bgcolor="white")
    st.plotly_chart(fig,width="stretch",theme=None)

def subset(data,dim,choice="All"):
    other = "Education" if dim=="Age band" else "Age band"
    return data[(data[other]==choice)&(data[dim]!="All")].copy()

def compare(s,dim):
    w = s.pivot(index=dim,columns="Group",values=["Median","People"])
    w.columns = [" ".join(c) for c in w.columns]
    w = w.reindex(ORDER[dim]).dropna().reset_index()
    w["Income gap (£)"] = w["Median Female"] - w["Median Male"]
    return w

def graph(s,dim,kind):
    opts = dict(color="Group",color_discrete_map=COLOURS,category_orders=ORDER,
                hover_data=["People","Q1","Q3"],labels={"Median":"Median annual income (£)"})
    if kind=="Income gap chart":
        fig = px.bar(compare(s,dim),x=dim,y="Income gap (£)",text="Income gap (£)",
                     color_discrete_sequence=["#00796b"],title="Female median minus male median")
    elif kind=="Grouped bar chart":
        fig = px.bar(s,x=dim,y="Median",text="Median",barmode="group",**opts,
                     title=f"Median annual income by {dim.lower()}")
    elif kind=="Trend":
        fig = px.line(s,x=dim,y="Median",markers=True,**opts,title="Median annual income by age")
        fig.update_traces(line_width=3,marker_size=10)
    else:
        ranges = kind=="Income range chart"
        extra = dict(error_x=s.Q3-s.Median,error_x_minus=s.Median-s.Q1) if ranges else {}
        fig = px.scatter(s,x="Median",y=dim,symbol="Group",**opts,**extra,
                         title="Medians and middle 50% of incomes" if ranges else "Median annual incomes")
        fig.update_traces(marker_size=12)
        fig.update_xaxes(tickprefix="£",tickformat=",",rangemode="tozero")
        show(fig)
        if ranges:
            st.caption("Dots mark medians. Lines span the first to third quartiles.")
        return
    if kind!="Trend":
        fig.update_traces(texttemplate="£%{text:,.0f}",textposition="outside",cliponaxis=False)
    fig.update_yaxes(tickprefix="£",tickformat=",",rangemode="tozero")
    show(fig)

def heat(data):
    cells = data.pivot(index=["Education","Age band"],columns="Group",values="Median")
    z = (cells.Female-cells.Male).unstack().reindex(index=ED,columns=AGES)
    fig = go.Figure(go.Heatmap(x=AGES,y=ED,z=z.values,colorscale=["#e0f2f1","#60c5b6","#004d40"],
        texttemplate="£%{z:,.0f}",hovertemplate="%{x} · %{y}<br>Gap £%{z:,.0f}<extra></extra>",
        hoverongaps=False,xgap=3,ygap=3,colorbar_title="Gap (£)"))
    for ed in ED:
        for age in AGES:
            if pd.isna(z.loc[ed,age]):
                fig.add_annotation(x=age,y=ed,text="Omitted",showarrow=False)
    fig.update_layout(title="Median income gap by age and education")
    show(fig)
    st.caption("Female minus male median. A comparison is omitted if either group has fewer than 30 people.")

if page==0:
    header("England Income & Socioeconomic Analysis","How does annual income vary across age, education and sex in this modified 2021 sample?")
    metrics(("Individuals","27,410"),("Households","10,565"),("Adult median","£20,000"),("Adult median gap","£14,460"))
    st.subheader("Project introduction")
    st.write("Among adults with a bachelor’s degree, the two group medians were £50 apart at ages 18–24 and £24,000 apart at 35–44. What does the overall gap hide?")
    st.subheader("Research objectives")
    for col,(title,body) in zip(st.columns(2)*2,[("01 · Income distribution","Compare medians and the middle half of incomes."),("02 · Age","Identify where the gap is widest."),("03 · Education","Compare qualifications within the same age bands."),("04 · Sensitivity","Check how excluding zero incomes changes the results.")]):
        with col.container(border=True):
            st.markdown(f"**{title}**")
            st.write(body)
    graph(subset(base,"Age band"),"Age band","Trend")
    note("Both medians peak at 45–54. The largest difference comes one age band later, reaching £21,110 at 55–64.")
    st.info("Choose Interactive Explorer to compare subgroups and download results.")
    st.caption("This modified teaching sample cannot provide national income estimates.")

elif page==1:
    header("Data Overview & Preparation","From household records to an adult income sample.")
    metrics(("Original records","27,410"),("Variables","9"),("Adults","20,118"),("Recorded incomes · adults","20,089"))
    st.subheader("Data dictionary and missing values")
    fields = pd.DataFrame({"Variable":["ID","Person_ID","Age","Mar_Stat","INC","Female","H8","Eth","Highest Ed"],
        "Description":["Household identifier","Person within household","Age in years","Marital status","Annual income (£)","Female identification (0 = yes)","All rooms behind a household-only door (0 = yes)","Ethnicity","Highest level of study"],
        "Missing":[0,0,0,6144,6173,0,0,0,1123]})
    fields["Missing (%)"]=(100*fields.Missing/27410).round(2)
    st.dataframe(fields,hide_index=True,width="stretch")
    show(px.bar(fields[fields.Missing>0],x="Missing",y="Variable",orientation="h",text="Missing",
                color_discrete_sequence=["#00796b"],title="Fields with missing values"),330)
    note("Of 6,173 missing income records, 6,144 belonged to children under 15. Only 29 adults lacked income.")
    st.subheader("Sample selection")
    st.write("Household and person identifiers jointly identify each row. I restricted the analysis to adults, removed missing income, kept recorded zeros and standardised education labels before calculating medians and quartiles.")
    show(go.Figure(go.Funnel(y=["All records","Adults","Recorded income","Positive income"],x=[27410,20118,20089,18180],
         textinfo="value+percent initial",marker_color=["#102a43","#176b87","#00796b","#4db6ac"])),350)
    st.info("The last stage is a sensitivity check. The primary sample includes 1,909 zero incomes.")
    st.subheader("Privacy and interpretation")
    st.write("The dashboard reads grouped summaries only. Counts overlap across levels and cannot be added together. The minimum of 30 per group is a reporting choice and does not guarantee precision.")

elif page==2:
    header("Income Analysis","Explore distributions, age patterns and differences within education levels.")
    metrics(("Adult mean","£29,275"),("Adult median","£20,000"),("Maximum","£720,000"))
    s = base[(base.Education=="All")&(base["Age band"]=="All")]
    chart = go.Figure()
    for r in s.itertuples():
        chart.add_scatter(x=[r.Q1,r.Median,r.Q3],y=[r.Group]*3,mode="lines+markers",name=r.Group,
            line=dict(color=COLOURS[r.Group],width=5),marker_size=[6,16,6],text=["Q1","Median","Q3"],
            hovertemplate="%{text} £%{x:,.0f}<extra></extra>")
    chart.update_layout(title="Middle half of adult incomes")
    chart.update_xaxes(tickprefix="£",tickformat=",",rangemode="tozero")
    show(chart,310)
    note("The female and male medians were £28,060 and £13,600. The middle ranges overlap from £13,500 to £27,800.")
    for kind in ["Trend","Income gap chart"]:
        graph(subset(base,"Age band"),"Age band",kind)
    note("The gap rises from £3,500 at 18–24 to £21,110 at 55–64 and falls to £12,000 at 65+. Different people make up each age group.")
    graph(subset(base,"Education"),"Education","Grouped bar chart")
    note("Both medians are highest at master’s level or above, reaching £62,400 and £37,200.")
    heat(base)
    note("Among bachelor’s degree holders, the gap was £50 at 18–24, £24,000 at 35–44 and £27,400 at 55–64.")

elif page==3:
    header("Interactive Income Explorer","Compare groups and download the displayed results.")
    scope = st.radio("Income observations",["All recorded","Positive only"],horizontal=True)
    data = df[df.Scope==scope]
    total = data[(data.Education=="All")&(data["Age band"]=="All")].set_index("Group")
    f,m = total.loc["Female","Median"],total.loc["Male","Median"]
    metrics(("Adults",f"{total.People.sum():,}"),("Female median",f"£{f:,.0f}"),("Male median",f"£{m:,.0f}"),("Median gap",f"£{f-m:,.0f}"))
    st.caption("Cards cover the entire income scope. The next three controls affect the comparison and download.")
    left,mid,right = st.columns(3)
    dim = left.selectbox("Compare by",list(ORDER))
    other = "Education" if dim=="Age band" else "Age band"
    choice = mid.selectbox("Filter by "+other,["All"]+ORDER[other])
    kind = right.selectbox("Visualisation",["Grouped bar chart","Median dot chart","Income gap chart","Income range chart"])
    s = subset(data,dim,choice)
    graph(s,dim,kind)
    table = compare(s,dim)
    gap = table["Income gap (£)"].abs()
    note(f"Largest absolute gap £{gap.max():,.0f} ({table.loc[gap.idxmax(),dim]}). Smallest £{gap.min():,.0f} ({table.loc[gap.idxmin(),dim]}).")
    st.subheader("Detailed comparison")
    st.dataframe(table,hide_index=True,width="stretch")
    export = table.copy()
    export[other] = choice
    export["Scope"] = scope
    st.download_button("Download comparison results",export.to_csv(index=False).encode("utf-8-sig"),"income_comparison.csv","text/csv")
    st.subheader("All age and education groups")
    heat(data)

elif page==4:
    header("Key Findings & Critical Discussion","How much does the overall figure conceal?")
    metrics(("Female · 9,583 adults","£28,060"),("Male · 10,506 adults","£13,600"),("Median difference","£14,460"))
    st.subheader("Age and education")
    st.write("The widest age gap occurs at 55–64 (£34,610 versus £13,500). The pound gap rises from £7,400 below secondary level to £25,200 at master’s level or above. Yet the male median increases from 47% to 60% of the female median across those levels.")
    heat(base)
    note("The female median is higher in all 29 retained comparisons. The £50 gap among young graduates could change direction with a small change in the sample.")
    st.subheader("Sensitivity to zero incomes")
    t = df[(df.Education=="All")&(df["Age band"]=="All")]
    st.dataframe(t[["Scope","Group","People","Median"]],hide_index=True,width="stretch")
    show(px.bar(t,x="Scope",y="Median",color="Group",barmode="group",color_discrete_map=COLOURS,
                text="Median",title="Effect of excluding recorded zeros",labels={"Median":"Median annual income (£)"}))
    metrics(("All recorded","£14,460"),("Positive only","£13,200"),("Reduction","8.71%"))
    note("Excluding 532 female and 1,377 male zero incomes narrows the gap by £1,260. The direction remains unchanged.")
    st.subheader("Implications and limits")
    st.write("Report the sample definition alongside any income comparison. Annual income cannot measure hourly pay. Occupation, hours worked and employment status are unavailable. Households can share economic circumstances. This unweighted snapshot cannot establish causation, discrimination or national patterns.")
    st.subheader("Future research")
    st.write("A household-level bootstrap could assess uncertainty. Quantile regression could investigate how differences vary across the income distribution. Representative data would be needed for national estimates.")

else:
    header("About the Project","Data preparation, exploratory analysis and interactive reporting.")
    st.subheader("Project background")
    st.write("This portfolio project extends my 7CS034 Data Science coursework at the University of Wolverhampton. I used R, ggplot2 and Quarto for the original investigation and Python and Streamlit for the interactive application.")
    st.subheader("Research questions")
    for i,q in enumerate(["How do annual incomes differ between the recorded groups?","Where is the age gap widest?","How does education relate to income?","Does the gap persist within age and education groups?","How does excluding zeros affect the results?"],1):
        st.write(f"**RQ{i}.** {q}")
    st.subheader("Technical implementation")
    st.table(pd.DataFrame({"Tools":["Python and Pandas","R and ggplot2","Plotly and Streamlit","Quarto and GitHub"],
        "Purpose":["Clean, group and summarise records","Explore distributions and subgroup patterns","Build interactive comparisons","Document and share the analysis"]}))
    st.subheader("John Bernard Conteh")
    st.write("My background spans physics, software engineering, teaching and banking. My research interests include explainable machine learning, algorithmic fairness, credit risk and financial inclusion.")
    st.markdown("""- MSc Artificial Intelligence, University of Wolverhampton
- BSc (Hons) Software Engineering with Multimedia, Limkokwing University of Creative Technology
- BSc (Hons) Physics, Fourah Bay College, University of Sierra Leone""")
    st.subheader("Source and methods")
    st.write("The University of Wolverhampton supplied the modified 2021 England household teaching data. The module brief codes female as 0. This analysis labels the other binary category male. Medians and quartiles were computed directly from individual records before aggregation.")
    st.markdown("[Census context](https://www.ons.gov.uk/census) · [R for Data Science](https://r4ds.hadley.nz/) · [Quarto](https://quarto.org/) · [Streamlit](https://streamlit.io/) · [Plotly](https://plotly.com/python/)")

st.html("""<div class="foot"><strong>England Income Explorer</strong><br>Developed by <b>John Bernard Conteh</b><br>
MSc Artificial Intelligence | University of Wolverhampton<br>Python · R · Pandas · Plotly · Streamlit · Quarto<br>
© 2025 John Bernard Conteh. All rights reserved.</div>""")
