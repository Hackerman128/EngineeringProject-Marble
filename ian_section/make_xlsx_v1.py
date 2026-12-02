import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.formatting.rule import ColorScaleRule, CellIsRule
from openpyxl.utils import get_column_letter
from openpyxl.comments import Comment

d=pd.read_csv("results/tests_v1.csv")
d["set"]=d["set"].str[0]          # "A" / "B"
F="Arial"
def font(**k): return Font(name=F, **k)
HDR=PatternFill("solid", fgColor="1F3A5F"); SUB=PatternFill("solid", fgColor="DCE6F1")
thin=Side(style="thin", color="BFBFBF"); BOX=Border(left=thin,right=thin,top=thin,bottom=thin)
wb=Workbook()

# ---------------- Tests ----------------
ws=wb.active; ws.title="Tests"
cols=["Test #","Set","Ramp speed (m/s)","Block top slope (deg)","Launch angle change (deg)","Bounciness (0-1)","Friction (0-1)",
      "Block shift X (mm)","Block shift Z (mm)","Result","Block hits","Landing offset from funnel centre (mm)","Time to funnel (ms)","Success (1/0)"]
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
for c,txt in (("J1","Success = marble hit the lucky block AND landed inside the exit funnel (the intended path). Funnel - missed block = flew straight into the funnel. Saved by catch ramp = fell onto the bottom catch ramp, which rolls it into the funnel. Miss = anything else."),
              ("L1","Horizontal distance from the funnel axis where the marble crossed the rim height. + = toward the block side. Inside the funnel if |offset| < 37 mm (45 mm mouth radius minus 8 mm marble radius). Blank when the catch ramp caught it."),
              ("E1","Change to the launch angle off the kicker, relative to the designed 40 degrees. + = steeper (higher) launch.")):
    ws[c].comment=Comment(txt,"Claude")
R=f"$2:$"  # helper
T="Tests"
def rng(col): return f"{T}!${col}$2:${col}${N}"

# ---------------- Summary ----------------
s=wb.create_sheet("Summary",0)
s.column_dimensions["A"].width=30
for col in "BCDEFGHIJ": s.column_dimensions[col].width=12
s["A1"]="FIRST DESIGN (jump + lucky block + catch ramps) - old tests"; s["A1"].font=font(bold=True,size=14)
s["A2"]="Accuracy = share of tests where the marble took the intended path: hit the lucky block, then landed in the exit funnel. Live formulas over the Tests sheet."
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
rows=[("All tests",None),("Set A: speed x angle","A"),("Set B: block mounting error","B")]
for i,(name,st) in enumerate(rows):
    r=5+i; lab(f"A{r}",name)
    if st is None:
        num(f"B{r}",f"=COUNTA({rng('J')})"); num(f"C{r}",f"=SUM({rng('N')})")
    else:
        num(f"B{r}",f'=COUNTIFS({rng("B")},"{st}")'); num(f"C{r}",f'=COUNTIFS({rng("B")},"{st}",{rng("J")},"Success")')
    pct(f"D{r}",f"=IF(B{r}=0,0,C{r}/B{r})")
lab("A8","Funnel without hitting block"); num("B8",f'=COUNTIFS({rng("J")},"Funnel - missed block")')
lab("A10","Saved by catch ramp"); num("B10",f'=COUNTIFS({rng("J")},"Saved by catch ramp")')
lab("A11","Reached funnel by any route",True); pct("D11",f'=IF(B5=0,0,(C5+B8+B10)/B5)')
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
r=13
r=breakdown(r,"By launch speed (m/s) - set A","C",sorted(d[d.set=="A"].speed.unique()),'0.0 "m/s"')
r=breakdown(r,"By block top slope (deg) - set A","D",sorted(d[d.set=="A"].tilt.unique()),'0"°"')
r=breakdown(r,"By launch angle change (deg) - set A","E",sorted(d[d.set=="A"].entry_dev.unique()),'+0"°";-0"°";0"°"')
r=breakdown(r,"By bounciness - set A","F",sorted(d[d.set=="A"].e.unique()),"0.00")
r=breakdown(r,"By friction - set A","G",sorted(d[d.set=="A"].mu.unique()),"0.00")

# heat map speed x tilt (set A)
top=13; c0=6   # column F
s.cell(row=top,column=c0,value="Accuracy: launch speed (rows) x block slope (columns) - set A").font=font(bold=True)
tilts=sorted(d[d.set=="A"].tilt.unique()); speeds=sorted(d[d.set=="A"].speed.unique())
s.cell(row=top+1,column=c0,value="Speed \\ Slope").font=font(bold=True,color="FFFFFF"); s.cell(row=top+1,column=c0).fill=HDR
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
s.cell(row=note_r,column=c0,value="Each cell = 18 tests (3 launch angles x 3 bounciness x 2 friction). Design value: 10° slope, ~1.2 m/s launch.").font=font(italic=True,color="595959",size=9)

# heat map cube shift (set B)
top2=note_r+2
s.cell(row=top2,column=c0,value="Accuracy: block shift Z (rows) x block shift X (columns), mm - set B").font=font(bold=True)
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
s.cell(row=top2+3+len(dzs),column=c0,value="Each cell = 9 tests (launch 1.1/1.2/1.3 m/s x bounciness 0.3/0.55/0.8), 10° slope, friction 0.2. + X = away from the funnel, + Z = up.").font=font(italic=True,color="595959",size=9)
s.freeze_panes="A4"

# ---------------- Variables ----------------
v=wb.create_sheet("Variables")
v.column_dimensions["A"].width=26; v.column_dimensions["B"].width=34; v.column_dimensions["C"].width=80
v.append(["Variable","Values tested","What it means"])
rows=[
("Design","First design (v1)","U-curve slide launches the marble up-left off a 40-deg kicker, it flies onto the lucky block (only the top face sloped 10 deg), bounces into the exit funnel. Bottom catch ramps under everything roll anything that falls short into the funnel."),
("Launch speed","0.6 - 1.8 m/s (set A); 1.1 / 1.2 / 1.3 (set B)","Speed leaving the kicker lip. Expected for this design: about 1.2 m/s."),
("Block top slope","0, 5, 10, 15, 20 deg","Slope of the block's top face. The first design used 10 deg."),
("Launch angle change","-6, 0, +6 deg","Change to the 40-deg launch angle (+ = steeper)."),
("Bounciness","0.30, 0.55, 0.80","Coefficient of restitution between marble and block."),
("Friction","0.1, 0.3 (set A); 0.2 (set B)","How much the block surface slows the marble's sliding at the bounce."),
("Block shift X / Z","-4 to +4 mm (set B)","Mounting error of the block. + X = away from the funnel, + Z = up."),
("Result","Success / Funnel - missed block / Saved by catch ramp / Miss","Success = hit the block and landed in the funnel (the intended path)."),
("Model","2D rigid-ball physics, 0.15 ms steps","Same physics as the new-design tests: full block outline (top and sides), funnel with backboard, catch ramp. Starts at the kicker lip; no spin or air drag. Simulations, not printed-part tests."),
]
for r_ in rows: v.append(list(r_))
for c in v[1]: c.font=font(bold=True,color="FFFFFF"); c.fill=HDR
for row in v.iter_rows(min_row=2):
    for c in row: c.font=font(); c.alignment=Alignment(wrap_text=True,vertical="top")

# ---------------- Compare ----------------
cp=wb.create_sheet("Compare",1)
cp.column_dimensions["A"].width=40; cp.column_dimensions["B"].width=22; cp.column_dimensions["C"].width=22
cp["A1"]="First design vs new design"; cp["A1"].font=font(bold=True,size=14)
for k,txt in enumerate(["Measure","First design (this file)","New design"]):
    c=cp.cell(row=3,column=1+k,value=txt); c.font=font(bold=True,color="FFFFFF"); c.fill=HDR; c.alignment=Alignment(horizontal="center",wrap_text=True)
cmp=[("Intended path accuracy - all tests","=Summary!D5",0.967251461988304),
     ("Intended path accuracy - speed x angle (set A)","=Summary!D6",0.96984126984127),
     ("Intended path accuracy - mounting error (set B)","=Summary!D7",0.96),
     ("Reached funnel by any route","=Summary!D11",0.967251461988304)]
for k,(name,f,newv) in enumerate(cmp):
    r=4+k; cp.cell(row=r,column=1,value=name).font=font()
    a=cp.cell(row=r,column=2,value=f); a.number_format="0.0%"; a.font=font(color="008000"); a.alignment=Alignment(horizontal="center")
    b=cp.cell(row=r,column=3,value=newv); b.number_format="0.0%"; b.font=font(color="0000FF"); b.alignment=Alignment(horizontal="center")
cp["C4"].comment=Comment("New-design values typed in from marble_accuracy_tests.xlsx (Summary sheet), same physics model and same number of tests (855).","Claude")
cp["A9"]="New-design numbers come from marble_accuracy_tests.xlsx (same model, 855 tests). In the new design every funnel landing went via the cube, so 'any route' equals accuracy."
cp["A9"].font=font(italic=True,color="595959",size=9)
wb.save("results/marble_accuracy_old_tests.xlsx"); print("saved",N-1,"tests")
