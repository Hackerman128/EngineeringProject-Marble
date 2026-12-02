import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.formatting.rule import ColorScaleRule, CellIsRule
from openpyxl.utils import get_column_letter
from openpyxl.comments import Comment

d=pd.read_csv("results/tests.csv")
d["set"]=d["set"].str[0]          # "A" / "B"
F="Arial"
def font(**k): return Font(name=F, **k)
HDR=PatternFill("solid", fgColor="1F3A5F"); SUB=PatternFill("solid", fgColor="DCE6F1")
thin=Side(style="thin", color="BFBFBF"); BOX=Border(left=thin,right=thin,top=thin,bottom=thin)
wb=Workbook()

# ---------------- Tests ----------------
ws=wb.active; ws.title="Tests"
cols=["Test #","Set","Ramp speed (m/s)","Cube tilt (deg)","Entry angle change (deg)","Bounciness (0-1)","Friction (0-1)",
      "Cube shift X (mm)","Cube shift Z (mm)","Result","Cube hits","Landing offset from funnel centre (mm)","Time to funnel (ms)","Success (1/0)"]
ws.append(cols)
for i,r in enumerate(d.itertuples(index=False), start=1):
    row=i+1
    ws.append([i,r.set,r.speed,r.tilt,r.entry_dev,r.e,r.mu,r.cube_dx,r.cube_dz,r.result,int(r.cube_hits),
               None if pd.isna(r.land_offset_mm) else float(r.land_offset_mm),
               None if pd.isna(r.time_ms) else int(r.time_ms), f'=IF(J{row}="Success",1,0)'])
N=len(d)+1
for c in ws[1]:
    c.font=font(bold=True,color="FFFFFF"); c.fill=HDR; c.alignment=Alignment(wrap_text=True,vertical="center",horizontal="center")
ws.row_dimensions[1].height=45
for row in ws.iter_rows(min_row=2,max_row=N):
    for c in row: c.font=font(color="0000FF" if c.column<=9 else "000000"); c.alignment=Alignment(horizontal="center")
for col,w in zip("ABCDEFGHIJKLMN",(8,6,10,10,12,11,10,10,10,20,8,16,12,10)): ws.column_dimensions[col].width=w
ws.freeze_panes="A2"; ws.auto_filter.ref=f"A1:N{N}"
ws.conditional_formatting.add(f"J2:J{N}",CellIsRule(operator="equal",formula=['"Success"'],fill=PatternFill("solid",fgColor="C6EFCE")))
ws.conditional_formatting.add(f"J2:J{N}",CellIsRule(operator="equal",formula=['"Miss"'],fill=PatternFill("solid",fgColor="FFC7CE")))
for c,txt in (("J1","Success = marble hit the cube AND landed inside the exit funnel. Funnel - missed cube = landed in funnel without touching the cube. Miss = anything else."),
              ("L1","Horizontal distance from the funnel axis where the marble crossed the rim height. + = toward the cube side. Inside the funnel if |offset| < 36 mm (44 mm mouth radius minus 8 mm marble radius)."),
              ("E1","Change to the direction the marble is moving when it reaches the hood, relative to the 9-degree ramp. + = heading more steeply down.")):
    ws[c].comment=Comment(txt,"Claude")
R=f"$2:$"  # helper
T="Tests"
def rng(col): return f"{T}!${col}$2:${col}${N}"

# ---------------- Summary ----------------
s=wb.create_sheet("Summary",0)
s.column_dimensions["A"].width=30
for col in "BCDEFGHIJ": s.column_dimensions[col].width=12
s["A1"]="Marble section - test accuracy"; s["A1"].font=font(bold=True,size=14)
s["A2"]="Accuracy = share of tests where the marble hit the cube and landed in the exit funnel. All numbers below are live formulas over the Tests sheet."
s["A2"].font=font(italic=True,color="595959")

def hdr(cell,txt):
    s[cell]=txt; s[cell].font=font(bold=True,color="FFFFFF"); s[cell].fill=HDR; s[cell].alignment=Alignment(horizontal="center",wrap_text=True)
def lab(cell,txt,bold=False):
    s[cell]=txt; s[cell].font=font(bold=bold)
def pct(cell,f):
    s[cell]=f; s[cell].number_format="0.0%"; s[cell].font=font(); s[cell].alignment=Alignment(horizontal="center"); s[cell].border=BOX
def num(cell,f,fmt="0"):
    s[cell]=f; s[cell].number_format=fmt; s[cell].font=font(); s[cell].alignment=Alignment(horizontal="center"); s[cell].border=BOX

# headline
hdr("A4","Overall"); hdr("B4","Tests"); hdr("C4","Successes"); hdr("D4","Accuracy")
rows=[("All tests",None),("Set A: speed x angle","A"),("Set B: cube mounting error","B")]
for i,(name,st) in enumerate(rows):
    r=5+i; lab(f"A{r}",name)
    if st is None:
        num(f"B{r}",f"=COUNTA({rng('J')})"); num(f"C{r}",f"=SUM({rng('N')})")
    else:
        num(f"B{r}",f'=COUNTIFS({rng("B")},"{st}")'); num(f"C{r}",f'=COUNTIFS({rng("B")},"{st}",{rng("J")},"Success")')
    pct(f"D{r}",f"=IF(B{r}=0,0,C{r}/B{r})")
lab("A8","Funnel without hitting cube"); num("B8",f'=COUNTIFS({rng("J")},"Funnel - missed cube")')
lab("A9","Complete misses"); num("B9",f'=COUNTIFS({rng("J")},"Miss")')

# one-variable breakdowns (set A)
def breakdown(top,title,col,values,unit_fmt):
    hdr(f"A{top}",title); hdr(f"B{top}","Tests"); hdr(f"C{top}","Successes"); hdr(f"D{top}","Accuracy")
    for i,v in enumerate(values):
        r=top+1+i; s[f"A{r}"]=v; s[f"A{r}"].number_format=unit_fmt; s[f"A{r}"].font=font(color="0000FF"); s[f"A{r}"].alignment=Alignment(horizontal="left")
        num(f"B{r}",f'=COUNTIFS({rng("B")},"A",{rng(col)},$A{r})')
        num(f"C{r}",f'=COUNTIFS({rng("B")},"A",{rng(col)},$A{r},{rng("J")},"Success")')
        pct(f"D{r}",f"=IF(B{r}=0,0,C{r}/B{r})")
    s.conditional_formatting.add(f"D{top+1}:D{top+len(values)}",ColorScaleRule(start_type="num",start_value=0.8,start_color="F8696B",mid_type="num",mid_value=0.95,mid_color="FFEB84",end_type="num",end_value=1,end_color="63BE7B"))
    return top+len(values)+2
r=11
r=breakdown(r,"By ramp speed (m/s) - set A","C",sorted(d[d.set=="A"].speed.unique()),'0.0 "m/s"')
r=breakdown(r,"By cube tilt (deg) - set A","D",sorted(d[d.set=="A"].tilt.unique()),'0"°"')
r=breakdown(r,"By entry angle change (deg) - set A","E",sorted(d[d.set=="A"].entry_dev.unique()),'+0"°";-0"°";0"°"')
r=breakdown(r,"By bounciness - set A","F",sorted(d[d.set=="A"].e.unique()),"0.00")
r=breakdown(r,"By friction - set A","G",sorted(d[d.set=="A"].mu.unique()),"0.00")

# heat map speed x tilt (set A)
top=11; c0=6   # column F
s.cell(row=top,column=c0,value="Accuracy: ramp speed (rows) x cube tilt (columns) - set A").font=font(bold=True)
tilts=sorted(d[d.set=="A"].tilt.unique()); speeds=sorted(d[d.set=="A"].speed.unique())
s.cell(row=top+1,column=c0,value="Speed \\ Tilt").font=font(bold=True,color="FFFFFF"); s.cell(row=top+1,column=c0).fill=HDR
for j,t in enumerate(tilts):
    c=s.cell(row=top+1,column=c0+1+j,value=float(t)); c.number_format='0"°"'; c.font=font(bold=True,color="FFFFFF"); c.fill=HDR; c.alignment=Alignment(horizontal="center")
for i,v in enumerate(speeds):
    rr=top+2+i; c=s.cell(row=rr,column=c0,value=float(v)); c.number_format='0.0 "m/s"'; c.font=font(bold=True); c.fill=SUB
    for j in range(len(tilts)):
        col=get_column_letter(c0+1+j); rc=f"{get_column_letter(c0)}{rr}"; tc=f"{col}${top+1}"
        f=(f'=IF(COUNTIFS({rng("B")},"A",{rng("C")},${rc},{rng("D")},{tc})=0,0,'
           f'COUNTIFS({rng("B")},"A",{rng("C")},${rc},{rng("D")},{tc},{rng("J")},"Success")/'
           f'COUNTIFS({rng("B")},"A",{rng("C")},${rc},{rng("D")},{tc}))')
        pct(f"{col}{rr}",f)
hm=f"{get_column_letter(c0+1)}{top+2}:{get_column_letter(c0+len(tilts))}{top+1+len(speeds)}"
s.conditional_formatting.add(hm,ColorScaleRule(start_type="num",start_value=0.8,start_color="F8696B",mid_type="num",mid_value=0.95,mid_color="FFEB84",end_type="num",end_value=1,end_color="63BE7B"))
note_r=top+3+len(speeds)
s.cell(row=note_r,column=c0,value="Each cell = 18 tests (3 entry angles x 3 bounciness x 2 friction). Design value: 30° tilt, ~1.0-1.15 m/s.").font=font(italic=True,color="595959",size=9)

# heat map cube shift (set B)
top2=note_r+2
s.cell(row=top2,column=c0,value="Accuracy: cube shift Z (rows) x cube shift X (columns), mm - set B").font=font(bold=True)
dxs=sorted(d[d.set=="B"].cube_dx.unique()); dzs=sorted(d[d.set=="B"].cube_dz.unique(),reverse=True)
s.cell(row=top2+1,column=c0,value="Z \\ X (mm)").font=font(bold=True,color="FFFFFF"); s.cell(row=top2+1,column=c0).fill=HDR
for j,v in enumerate(dxs):
    c=s.cell(row=top2+1,column=c0+1+j,value=float(v)); c.number_format='+0;-0;0'; c.font=font(bold=True,color="FFFFFF"); c.fill=HDR; c.alignment=Alignment(horizontal="center")
for i,v in enumerate(dzs):
    rr=top2+2+i; c=s.cell(row=rr,column=c0,value=float(v)); c.number_format='+0;-0;0'; c.font=font(bold=True); c.fill=SUB
    for j in range(len(dxs)):
        col=get_column_letter(c0+1+j); rc=f"${get_column_letter(c0)}{rr}"; tc=f"{col}${top2+1}"
        f=(f'=IF(COUNTIFS({rng("B")},"B",{rng("I")},{rc},{rng("H")},{tc})=0,0,'
           f'COUNTIFS({rng("B")},"B",{rng("I")},{rc},{rng("H")},{tc},{rng("J")},"Success")/'
           f'COUNTIFS({rng("B")},"B",{rng("I")},{rc},{rng("H")},{tc}))')
        pct(f"{col}{rr}",f)
hm2=f"{get_column_letter(c0+1)}{top2+2}:{get_column_letter(c0+len(dxs))}{top2+1+len(dzs)}"
s.conditional_formatting.add(hm2,ColorScaleRule(start_type="num",start_value=0.8,start_color="F8696B",mid_type="num",mid_value=0.95,mid_color="FFEB84",end_type="num",end_value=1,end_color="63BE7B"))
s.cell(row=top2+3+len(dzs),column=c0,value="Each cell = 9 tests (speeds 0.8/1.1/1.4 m/s x bounciness 0.3/0.55/0.8), 30° tilt, friction 0.2. + X = away from the funnel, + Z = up.").font=font(italic=True,color="595959",size=9)
s.freeze_panes="A4"

# ---------------- Variables ----------------
v=wb.create_sheet("Variables")
v.column_dimensions["A"].width=26; v.column_dimensions["B"].width=34; v.column_dimensions["C"].width=80
v.append(["Variable","Values tested","What it means"])
rows=[
("Ramp speed","0.6 - 1.8 m/s (set A); 0.8 / 1.1 / 1.4 (set B)","How fast the marble is rolling when it reaches the hood at the end of the ramp. Expected for this design: about 1.0-1.15 m/s (depends on how fast your partner's spiral drops it in)."),
("Cube tilt","20, 25, 30, 35, 40 deg","How far the ? cube is rotated. The printed design uses 30 deg."),
("Entry angle change","-6, 0, +6 deg","Direction the marble is moving when it enters the hood, relative to the 9-deg ramp (e.g. if it hops on the ramp). + = steeper down."),
("Bounciness","0.30, 0.55, 0.80","Coefficient of restitution between marble and cube. Glass on PLA/PETG is usually around 0.5-0.7."),
("Friction","0.1, 0.3 (set A); 0.2 (set B)","How much the cube surface slows the marble's sliding at the bounce."),
("Cube shift X / Z","-4 to +4 mm (set B)","Mounting error: how far the printed cube sits from its designed position. + X = away from the funnel, + Z = up."),
("Result","Success / Funnel - missed cube / Miss","Success = hit the cube and landed in the exit funnel."),
("Model","2D rigid-ball physics, 0.15 ms steps","Covers ramp end -> hood -> cube -> exit funnel (with backboard). Gravity, restitution and friction at each contact; no spin or air drag. The top catch/curve was checked separately in the Blender sim. Results are simulations, not printed-part tests."),
]
for r_ in rows: v.append(list(r_))
for c in v[1]: c.font=font(bold=True,color="FFFFFF"); c.fill=HDR
for row in v.iter_rows(min_row=2):
    for c in row: c.font=font(); c.alignment=Alignment(wrap_text=True,vertical="top")

wb.save("results/marble_accuracy_tests.xlsx"); print("saved",N-1,"tests")
