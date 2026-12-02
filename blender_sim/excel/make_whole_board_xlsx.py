from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.chart import BarChart, Reference
from openpyxl.chart.label import DataLabelList
from openpyxl.utils import get_column_letter as L
from openpyxl.formatting.rule import CellIsRule
import os, sys, json
DATA=sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","data","whole_board_results.json")
rows=[dict(e=r["e"],mu=r["mu"],du=r["du"],dz=r["dz"],shae=r["shae"],ian=r["ian"],ant=r["ant_drop"],flap=r["flap_hit"],exit=r["exit"],
           flag=r["flag_deg"],lu=r["last"][0],lz=r["last"][2],rerun=bool(r.get("rerun"))) for r in json.load(open(DATA))]
F="Arial"; H=Font(name=F,bold=True,color="FFFFFF"); B=Font(name=F,bold=True); N=Font(name=F); BLUE=Font(name=F,color="0000FF")
HF=PatternFill("solid",fgColor="2F5597"); SF=PatternFill("solid",fgColor="DDEBF7"); thin=Side(style="thin",color="BFBFBF"); BD=Border(top=thin,bottom=thin,left=thin,right=thin)
wb=Workbook(); S=wb.active; S.title="Summary"; T=wb.create_sheet("Tests"); NT=wb.create_sheet("Notes")
# ---------------- Tests ----------------
hdr=["Test #","Marble bounciness (e)","Effective bounciness (e x 0.6)","Friction (mu)","Drop offset (mm)","Drop height (mm)",
     "Reached Ian hopper (s)","Reached Antonio (s)","Antonio drop -> curve (s)","Hit flag flap (s)","Reached Group 2 (s)",
     "Flag raise (deg)","Result","Furthest stage","Stopped at u (mm)","Stopped at z (mm)","Note"]
T.append(hdr)
for c in T[1]: c.font=H; c.fill=HF; c.alignment=Alignment(wrap_text=True,horizontal="center",vertical="center"); c.border=BD
T.row_dimensions[1].height=45
n=len(rows); last=n+1
for i,r in enumerate(rows,start=2):
    vals=[i-1,r["e"],f"=B{i}*Notes!$B$4",r["mu"],r["du"],r["dz"],r["shae"],r["ian"],r["ant"],r["flap"],r["exit"],r["flag"],
          f'=IF(K{i}="","FAIL","PASS")',
          f'=IF(K{i}<>"","Group 2",IF(J{i}<>"","Flag flap",IF(I{i}<>"","Antonio curve",IF(H{i}<>"","Antonio catch",IF(G{i}<>"","Ian hopper","Shae")))))',
          None if r["exit"] else r["lu"], None if r["exit"] else r["lz"],
          ("Stalled at the flag flap (flap lifted 59.6 deg, marble stopped)" if not r["exit"] else ("Took >4 s; re-run with a longer 8.3 s window" if r["rerun"] else ""))]
    T.append(vals)
    for j,c in enumerate(T[i],start=1):
        c.font=BLUE if j in (2,4,5,6) else N; c.border=BD; c.alignment=Alignment(horizontal="center")
        if j in (7,8,9,10,11): c.number_format="0.000"
        if j==3: c.number_format="0.00"
        if j in (12,15,16): c.number_format="0.0"
    T.cell(i,17).alignment=Alignment(horizontal="left")
T.conditional_formatting.add(f"M2:M{last}",CellIsRule(operator="equal",formula=['"PASS"'],fill=PatternFill("solid",fgColor="C6EFCE"),font=Font(name=F,color="006100",bold=True)))
T.conditional_formatting.add(f"M2:M{last}",CellIsRule(operator="equal",formula=['"FAIL"'],fill=PatternFill("solid",fgColor="FFC7CE"),font=Font(name=F,color="9C0006",bold=True)))
for j,w in enumerate([7,11,13,9,10,10,11,11,12,10,11,9,8,14,10,10,52],start=1): T.column_dimensions[L(j)].width=w
T.freeze_panes="B2"
R=lambda col: f"Tests!${col}$2:${col}${last}"
# ---------------- Summary ----------------
S.column_dimensions["A"].width=34
for c in "BCDEFG": S.column_dimensions[c].width=14
S["A1"]="Whole-Board Marble Run - Simulation Results"; S["A1"].font=Font(name=F,bold=True,size=16,color="2F5597")
S["A2"]="Shae (top) -> Ian (middle) -> Antonio (bottom) -> hand-off to Group 2. Blender 3D rigid-body simulation, 54 runs."; S["A2"].font=Font(name=F,italic=True,color="595959")
def hrow(r,labels):
    for j,t in enumerate(labels): c=S.cell(r,1+j,t); c.font=H; c.fill=HF; c.border=BD; c.alignment=Alignment(horizontal="center",wrap_text=True)
def put(r,c,v,fmt=None,bold=False):
    x=S.cell(r,c,v); x.font=B if bold else N; x.border=BD
    if fmt: x.number_format=fmt
    if c>1: x.alignment=Alignment(horizontal="center")
    return x
hrow(4,["Key results","Value"])
k=[("Total runs",f"=COUNTA({R('A')})","0"),("Runs that reached Group 2",f'=COUNTIF({R("M")},"PASS")',"0"),
   ("Overall success rate","=B6/B5","0.0%"),("Failed runs","=B5-B6","0"),
   ("Average total run time (s)",f"=AVERAGE({R('K')})","0.00"),("Fastest run (s)",f"=MIN({R('K')})","0.00"),
   ("Slowest run (s)",f"=MAX({R('K')})","0.00"),("Average flag raise (deg)",f'=AVERAGEIF({R("M")},"PASS",{R("L")})',"0.0")]
for i,(a,f,fm) in enumerate(k,start=5): put(i,1,a,bold=True); put(i,2,f,fm)
S["B7"].font=Font(name=F,bold=True,color="006100",size=12)
# stage pass rates
hrow(14,["Stage (cumulative)","Runs reaching","Pass rate","Avg time (s)"])
stages=[("1. Shae -> Ian hopper","G"),("2. Ian -> Antonio catch","H"),("3. Antonio drop + curve","I"),("4. Hits flag flap","J"),("5. Hand-off to Group 2","K")]
for i,(nm,col) in enumerate(stages,start=15):
    put(i,1,nm,bold=True); put(i,2,f"=COUNT({R(col)})","0"); put(i,3,f"=B{i}/$B$5","0.0%"); put(i,4,f"=AVERAGE({R(col)})","0.000")
# segment durations
hrow(21,["Segment","Avg duration (s)"])
segs=[("Shae's pipe slide","=D15"),("Ian's section","=D16-D15"),("Antonio drop + curve","=D17-D16"),("Track to flag","=D18-D17"),("Flag -> Group 2","=D19-D18")]
for i,(nm,f) in enumerate(segs,start=22): put(i,1,nm,bold=True); put(i,2,f,"0.000")
# by variable
def var_table(r0,title,col,vals,fmt):
    hrow(r0,[title,"Runs","Passed","Success %","Avg time (s)"])
    for i,v in enumerate(vals,start=r0+1):
        put(i,1,v,fmt,bold=True).alignment=Alignment(horizontal="left")
        put(i,2,f"=COUNTIF({R(col)},A{i})","0"); put(i,3,f'=COUNTIFS({R(col)},A{i},{R("M")},"PASS")',"0")
        put(i,4,f"=C{i}/B{i}","0.0%"); put(i,5,f'=AVERAGEIFS({R("K")},{R(col)},A{i},{R("M")},"PASS")',"0.000")
    return r0+len(vals)
e1=var_table(28,"Marble bounciness (e)","B",[0.5,0.7,0.9],"0.0")
e2=var_table(e1+2,"Friction (mu)","D",[0.2,0.4,0.6],"0.0")
e3=var_table(e2+2,"Start offset (mm)","E",[-10,0,10],"0")
e4=var_table(e3+2,"Extra drop height (mm)","F",[0,40],"0")
# exit-time histogram
h0=e4+2; hrow(h0,["Total time bin (s)","From","To","Runs"])
bins=[(3.0,3.4),(3.4,3.6),(3.6,3.8),(3.8,4.0),(4.0,4.2),(4.2,4.4)]
for i,(a,b) in enumerate(bins,start=h0+1):
    put(i,1,f"{a:.1f} - {b:.1f}",bold=True); put(i,2,a,"0.0"); put(i,3,b,"0.0"); put(i,4,f'=COUNTIFS({R("K")},">="&B{i},{R("K")},"<"&C{i})',"0")
hend=h0+len(bins)
for r in list(range(15,20))+list(range(22,27)):
    for c in range(1,6 if r<20 else 3):
        if S.cell(r,c).value is not None and r%2==0: S.cell(r,c).fill=SF
# charts
def bar(title,ytitle,cats,data,anchor,pct=False,ymax=None,color="2F5597",w=16,h=7.5):
    ch=BarChart(); ch.type="col"; ch.title=title; ch.y_axis.title=ytitle; ch.style=10
    ch.add_data(data,titles_from_data=True); ch.set_categories(cats); ch.legend=None
    ch.width=w; ch.height=h; ch.roundedCorners=False
    ch.x_axis.delete=False; ch.y_axis.delete=False
    if pct: ch.y_axis.number_format="0%"; ch.y_axis.scaling.min=0; ch.y_axis.scaling.max=ymax or 1.0
    s=ch.series[0]; s.graphicalProperties.solidFill=color; s.graphicalProperties.line.solidFill=color
    s.dLbls=DataLabelList(); s.dLbls.showVal=True; s.dLbls.showSerName=False; s.dLbls.showCatName=False; s.dLbls.showLegendKey=False; s.dLbls.showPercent=False
    if pct: s.dLbls.numFmt="0.0%"
    ch.title.overlay=False; ch.x_axis.title=None
    S.add_chart(ch,anchor)
bar("Pass rate at each stage","Runs reaching stage",Reference(S,min_col=1,min_row=15,max_row=19),Reference(S,min_col=3,min_row=14,max_row=19),"H4",pct=True)
bar("Average time spent in each section","Seconds",Reference(S,min_col=1,min_row=22,max_row=26),Reference(S,min_col=2,min_row=21,max_row=26),"H20",color="ED7D31")
bar("Success rate by marble bounciness","Success %",Reference(S,min_col=1,min_row=29,max_row=31),Reference(S,min_col=4,min_row=28,max_row=31),"H36",pct=True,color="70AD47",w=8,h=7)
bar("Success rate by friction","Success %",Reference(S,min_col=1,min_row=e1+3,max_row=e2),Reference(S,min_col=4,min_row=e1+2,max_row=e2),"M36",pct=True,color="70AD47",w=8,h=7)
bar("Total run time distribution","Runs",Reference(S,min_col=1,min_row=h0+1,max_row=hend),Reference(S,min_col=4,min_row=h0,max_row=hend),"H51",color="5B9BD5")
# ---------------- Notes ----------------
NT.column_dimensions["A"].width=34; NT.column_dimensions["B"].width=95
NT["A1"]="How these tests were run"; NT["A1"].font=Font(name=F,bold=True,size=14,color="2F5597")
notes=[("Part bounciness (restitution)",0.6,"Restitution set on every printed part in Blender. Effective bounciness of a hit = marble e x this value (column C on Tests)."),
 ("Simulator","Blender 5.3 rigid-body (Bullet)","120 frames/s, 40 substeps per frame; printed parts are MESH colliders, the flag lever is a hinged compound body."),
 ("Design tested","Original whole-board design","Shae's switchback pipe slide -> Ian's slide + lucky block + funnel -> Antonio's catch, long drop, momentum curve, flag flap, exit hood to Group 2."),
 ("Variables (3 x 3 x 3 x 2 = 54)","e, mu, offset, height","Marble bounciness 0.5/0.7/0.9; friction 0.2/0.4/0.6; marble start offset -10/0/+10 mm sideways at Shae's start funnel; extra start height 0 or +40 mm."),
 ("PASS","Reached Group 2","The marble left Antonio's exit hood (past the board's right edge, near the bottom)."),
 ("Long runs","9 runs re-checked","9 runs had not finished in the first 4 s window; they were re-run for 8.3 s. 8 of them finished (4.0-4.3 s); 1 stalled at the flag flap."),
 ("Limits","Simulation, not the real print","Real PLA, layer lines and screw-fit misalignment change friction and bounce. Treat the numbers as a comparison between conditions, then test the printed parts.")]
for i,(a,b,c) in enumerate(notes,start=3):
    NT.cell(i+1 if False else i+1-1+0,1)  # noop
for i,(a,b,c) in enumerate(notes,start=3):
    NT.cell(i,1,a).font=B
    x=NT.cell(i,2,f"{b} - {c}" if i!=4 else None)
NT["A4"]="Part bounciness (restitution)"; NT["B4"]=0.6; NT["B4"].font=BLUE; NT["B4"].alignment=Alignment(horizontal="left")
NT["A3"]="Inputs in blue are simulation settings; change B4 to update column C."; NT["A3"].font=Font(name=F,italic=True,color="595959"); NT["B3"]=None
r=5
for a,b,c in notes[1:]:
    NT.cell(r,1,a).font=B; x=NT.cell(r,2,f"{b}: {c}"); x.font=N; x.alignment=Alignment(wrap_text=True,vertical="top"); NT.row_dimensions[r].height=32; r+=1
NT.cell(r+1,1,"Explanation of B4").font=B; NT.cell(r+1,2,notes[0][2]).font=N; NT.cell(r+1,2).alignment=Alignment(wrap_text=True)
for row in NT.iter_rows():
    for c in row:
        if c.font is None or c.font.name!=F: c.font=Font(name=F,bold=c.font.bold if c.font else False,color=c.font.color if c.font else None)
wb.save("whole_board_sim_tests.xlsx"); print("saved")
