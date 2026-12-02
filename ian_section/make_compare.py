import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.chart.label import DataLabelList
from openpyxl.comments import Comment

F="Arial"
def font(**k): return Font(name=F,**k)
HDR=PatternFill("solid",fgColor="1F3A5F"); SUB=PatternFill("solid",fgColor="DCE6F1")
thin=Side(style="thin",color="BFBFBF"); BOX=Border(left=thin,right=thin,top=thin,bottom=thin)
NEW_C,OLD_C="2E75B6","C55A11"
wb=Workbook(); cmp=wb.active; cmp.title="Comparison"

# ---------- data sheets ----------
def data_sheet(name,csv,ang_label,dev_label,obj):
    d=pd.read_csv(csv); d["set"]=d["set"].str[0]
    ws=wb.create_sheet(name)
    cols=["Test #","Set","Speed (m/s)",ang_label,dev_label,"Bounciness","Friction",f"{obj} shift X (mm)",f"{obj} shift Z (mm)",
          "Result",f"{obj} hits","Landing offset (mm)","Time (ms)","Success (1/0)"]
    ws.append(cols)
    for i,r in enumerate(d.itertuples(index=False),start=1):
        ws.append([i,r.set,r.speed,r.tilt,r.entry_dev,r.e,r.mu,r.cube_dx,r.cube_dz,r.result,int(r.cube_hits),
                   None if pd.isna(r.land_offset_mm) else float(r.land_offset_mm),
                   None if pd.isna(r.time_ms) else int(r.time_ms),f'=IF(J{i+1}="Success",1,0)'])
    for c in ws[1]:
        c.font=font(bold=True,color="FFFFFF"); c.fill=HDR; c.alignment=Alignment(wrap_text=True,horizontal="center",vertical="center")
    ws.row_dimensions[1].height=40
    for row in ws.iter_rows(min_row=2):
        for c in row: c.font=font(color="0000FF" if c.column<=9 else "000000"); c.alignment=Alignment(horizontal="center")
    for col,w in zip("ABCDEFGHIJKLMN",(8,6,10,12,13,11,9,11,11,22,8,12,10,10)): ws.column_dimensions[col].width=w
    ws.freeze_panes="A2"; ws.auto_filter.ref=f"A1:N{len(d)+1}"
    return d,len(d)+1
dn,Nn=data_sheet("New design data","results/tests.csv","Cube tilt (deg)","Entry angle change (deg)","Cube")
do,No=data_sheet("First design data","results/tests_v1.csv","Block slope (deg)","Launch angle change (deg)","Block")
def R(sheet,N,col): return f"'{sheet}'!${col}$2:${col}${N}"
NEW=("New design data",Nn); OLD=("First design data",No)
def acc(src,conds):
    """conds: list of (col, criterion-expression)"""
    sh,N=src
    c=",".join(f"{R(sh,N,col)},{crit}" for col,crit in conds)
    tot=f"COUNTIFS({c})" if conds else f"COUNTA({R(sh,N,'J')})"
    succ=f"COUNTIFS({c},{R(sh,N,'J')},\"Success\")" if conds else f"SUM({R(sh,N,'N')})"
    return f"=IF({tot}=0,0,{succ}/{tot})"

# ---------- comparison tables ----------
cmp.column_dimensions["A"].width=34; cmp.column_dimensions["B"].width=14; cmp.column_dimensions["C"].width=14
cmp["A1"]="Marble section: first design vs new design"; cmp["A1"].font=font(bold=True,size=14)
cmp["A2"]=("Accuracy = marble takes the intended path (hits the block/cube, then lands in the exit funnel). "
           "855 simulated tests per design, same 2D physics model. All numbers are live formulas over the two data sheets.")
cmp["A2"].font=font(italic=True,color="595959")
def header(r,first):
    for k,t in enumerate((first,"New design","First design")):
        c=cmp.cell(row=r,column=1+k,value=t); c.font=font(bold=True,color="FFFFFF"); c.fill=HDR; c.alignment=Alignment(horizontal="center",wrap_text=True)
def put(r,label,fn,fo,fmt="0.0%",label_fmt=None):
    a=cmp.cell(row=r,column=1,value=label); a.font=font(color="0000FF" if label_fmt else "000000",bold=False)
    if label_fmt: a.number_format=label_fmt; a.alignment=Alignment(horizontal="left")
    for k,f in ((2,fn),(3,fo)):
        c=cmp.cell(row=r,column=k,value=f); c.number_format=fmt; c.font=font(); c.alignment=Alignment(horizontal="center"); c.border=BOX
tables={}
r=4
def table(title,first,rows):
    global r
    cmp.cell(row=r,column=1,value=title).font=font(bold=True); r+=1
    header(r,first); h=r; r+=1
    for row in rows: put(r,*row); r+=1
    tables[title]=(h,r-1); r+=1
    return h,r-2

t_over=table("Overall accuracy","Measure",[
    ("All tests",acc(NEW,[]),acc(OLD,[])),
    ("Speed x angle tests (set A)",acc(NEW,[("B",'"A"')]),acc(OLD,[("B",'"A"')])),
    ("Mounting-error tests (set B)",acc(NEW,[("B",'"B"')]),acc(OLD,[("B",'"B"')])),
    ("Reached funnel by any route",
     f"=(COUNTIFS({R(*NEW,'J')},\"Success\")+COUNTIFS({R(*NEW,'J')},\"Funnel - missed cube\")+COUNTIFS({R(*NEW,'J')},\"Saved by catch ramp\"))/COUNTA({R(*NEW,'J')})",
     f"=(COUNTIFS({R(*OLD,'J')},\"Success\")+COUNTIFS({R(*OLD,'J')},\"Funnel - missed block\")+COUNTIFS({R(*OLD,'J')},\"Saved by catch ramp\"))/COUNTA({R(*OLD,'J')})"),
])
t_out=table("Outcome counts (all 855 tests)","Outcome",[
    ("Success (intended path)",f'=COUNTIFS({R(*NEW,"J")},"Success")',f'=COUNTIFS({R(*OLD,"J")},"Success")',"0"),
    ("Funnel, skipped block/cube",f'=COUNTIFS({R(*NEW,"J")},"Funnel - missed cube")',f'=COUNTIFS({R(*OLD,"J")},"Funnel - missed block")',"0"),
    ("Saved by catch ramp",f'=COUNTIFS({R(*NEW,"J")},"Saved by catch ramp")',f'=COUNTIFS({R(*OLD,"J")},"Saved by catch ramp")',"0"),
    ("Miss",f'=COUNTIFS({R(*NEW,"J")},"Miss")',f'=COUNTIFS({R(*OLD,"J")},"Miss")',"0"),
])
speeds=sorted(dn[dn.set=="A"].speed.unique())
rows=[]
for s in speeds:
    rows.append((float(s),acc(NEW,[("B",'"A"'),("C",f"{s}")]),acc(OLD,[("B",'"A"'),("C",f"{s}")]),"0.0%",'0.0 "m/s"'))
t_speed=table("By marble speed (set A)","Speed",rows)
tn=sorted(dn[dn.set=="A"].tilt.unique()); to=sorted(do[do.set=="A"].tilt.unique())
rows=[]
for a,b in zip(tn,to):
    lab=f"cube {a:g}° / block {b:g}°"+(" (designs)" if (a==30 and b==10) else "")
    rows.append((lab,acc(NEW,[("B",'"A"'),("D",f"{a}")]),acc(OLD,[("B",'"A"'),("D",f"{b}")])))
t_ang=table("By angle of the bounce surface (set A)","Angle tested",rows)
rows=[(float(v),acc(NEW,[("B",'"A"'),("E",f"{v}")]),acc(OLD,[("B",'"A"'),("E",f"{v}")]),"0.0%",'+0"°";-0"°";0"°"') for v in (-6,0,6)]
t_dev=table("By entry / launch angle change (set A)","Angle change",rows)
rows=[(float(v),acc(NEW,[("B",'"A"'),("F",f"{v}")]),acc(OLD,[("B",'"A"'),("F",f"{v}")]),"0.0%","0.00") for v in (0.3,0.55,0.8)]
t_e=table("By bounciness (set A)","Bounciness",rows)
rows=[(float(v),acc(NEW,[("B",'"A"'),("G",f"{v}")]),acc(OLD,[("B",'"A"'),("G",f"{v}")]),"0.0%","0.00") for v in (0.1,0.3)]
t_mu=table("By friction (set A)","Friction",rows)
rows=[(float(v),acc(NEW,[("B",'"B"'),("H",f"{v}")]),acc(OLD,[("B",'"B"'),("H",f"{v}")]),"0.0%",'+0 "mm";-0 "mm";0 "mm"') for v in (-4,-2,0,2,4)]
t_dx=table("By block/cube shift X (set B)","Shift X",rows)
rows=[(float(v),acc(NEW,[("B",'"B"'),("I",f"{v}")]),acc(OLD,[("B",'"B"'),("I",f"{v}")]),"0.0%",'+0 "mm";-0 "mm";0 "mm"') for v in (-4,-2,0,2,4)]
t_dz=table("By block/cube shift Z (set B)","Shift Z",rows)
cmp.cell(row=r,column=1,value=("Speed means ramp speed at the hood (new design) and launch speed off the kicker (first design). "
     "Set B speeds: new 0.8/1.1/1.4 m/s, first 1.1/1.2/1.3 m/s (around each design's expected speed). + X = away from the funnel, + Z = up.")).font=font(italic=True,color="595959",size=9)
cmp.cell(row=r,column=1).alignment=Alignment(wrap_text=True); cmp.merge_cells(start_row=r,start_column=1,end_row=r+2,end_column=3)
cmp.freeze_panes="A4"

# ---------- charts ----------
def style(ch,title,ytitle,xtitle=None,pct=True):
    ch.title=title; ch.roundedCorners=False; ch.height=7.2; ch.width=15.5
    ch.y_axis.title=ytitle; ch.x_axis.delete=False; ch.y_axis.delete=False
    if xtitle: ch.x_axis.title=xtitle
    if pct: ch.y_axis.numFmt="0%"; ch.y_axis.scaling.min=0; ch.y_axis.scaling.max=1
    ch.legend.position="b"; ch.legend.overlay=False
    for s,col in zip(ch.series,(NEW_C,OLD_C)):
        if isinstance(ch,BarChart): s.graphicalProperties.solidFill=col; s.graphicalProperties.line.solidFill=col
        else: s.graphicalProperties.line.solidFill=col; s.graphicalProperties.line.width=28000; s.marker.symbol="circle"; s.marker.size=7; s.marker.graphicalProperties.solidFill=col; s.smooth=False
def add(kind,tbl,title,ytitle,anchor,xtitle=None,pct=True,labels=True):
    h,last=tables[tbl]
    ch=BarChart() if kind=="bar" else LineChart()
    if kind=="bar": ch.type="col"; ch.grouping="clustered"; ch.overlap=-10
    data=Reference(cmp,min_col=2,max_col=3,min_row=h,max_row=last)
    cats=Reference(cmp,min_col=1,min_row=h+1,max_row=last)
    ch.add_data(data,titles_from_data=True); ch.set_categories(cats)
    style(ch,title,ytitle,xtitle,pct)
    if labels and kind=="bar":
        ch.dataLabels=DataLabelList(); ch.dataLabels.showVal=True; ch.dataLabels.showSerName=False; ch.dataLabels.showCatName=False; ch.dataLabels.showLegendKey=False; ch.dataLabels.showPercent=False; ch.dataLabels.position='outEnd'
        if pct: ch.dataLabels.numFmt="0%"
    cmp.add_chart(ch,anchor)
add("bar","Overall accuracy","Overall accuracy: new vs first design","Accuracy","E4")
add("bar","Outcome counts (all 855 tests)","Where the marble ended up (855 tests each)","Tests","N4",pct=False)
add("line","By marble speed (set A)","Accuracy vs marble speed","Accuracy","E19","Speed (m/s)")
add("bar","By angle of the bounce surface (set A)","Accuracy vs angle of the bounce surface","Accuracy","N19",labels=False)
add("bar","By entry / launch angle change (set A)","Accuracy vs entry/launch angle change","Accuracy","E34")
add("bar","By bounciness (set A)","Accuracy vs bounciness","Accuracy","N34")
add("line","By block/cube shift X (set B)","Accuracy vs mounting error, sideways (X)","Accuracy","E49","Shift (mm)")
add("line","By block/cube shift Z (set B)","Accuracy vs mounting error, up/down (Z)","Accuracy","N49","Shift (mm)")

# ---------- notes ----------
n=wb.create_sheet("Notes")
n.column_dimensions["A"].width=24; n.column_dimensions["B"].width=95
rows=[("Item","Details"),
("First design","U-curve slide launches the marble up-left off a 40-deg kicker; it flies onto the lucky block (top face sloped 10 deg) and bounces into the exit funnel. Bottom catch ramps roll anything that falls short into the funnel."),
("New design","Catch at top right -> 9-deg ramp pointing left -> curved hood turns the marble straight down -> tilted cube (30 deg) -> exit funnel. No catch ramps."),
("Accuracy","Share of tests where the marble hit the block/cube AND landed in the exit funnel (the intended path)."),
("Variables","Speed, angle of the bounce surface, entry/launch angle change (-6/0/+6 deg), bounciness (0.3/0.55/0.8), friction (0.1/0.3), and block/cube mounting error (+/-4 mm)."),
("Model","2D rigid-ball physics, 0.15 ms steps, full outline of the block/cube, funnel with backboard, catch ramps for the first design. No spin or air drag. These are simulations, not printed-part tests."),
("Colours","Blue text = test inputs. Black = formulas.")]
for x in rows: n.append(list(x))
for c in n[1]: c.font=font(bold=True,color="FFFFFF"); c.fill=HDR
for row in n.iter_rows(min_row=2):
    for c in row: c.font=font(); c.alignment=Alignment(wrap_text=True,vertical="top")
wb.save("results/marble_design_comparison.xlsx"); print("ok")
