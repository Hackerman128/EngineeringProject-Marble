import json
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.chart import BarChart, Reference
from openpyxl.chart.label import DataLabelList
from openpyxl.utils import get_column_letter as CL
from openpyxl.formatting.rule import CellIsRule
import os, sys
DATA=sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","data","segment_results.json")
D=json.load(open(DATA))
F="Arial"; H=Font(name=F,bold=True,color="FFFFFF"); B=Font(name=F,bold=True); N=Font(name=F); BLUE=Font(name=F,color="0000FF")
thin=Side(style="thin",color="BFBFBF"); BD=Border(top=thin,bottom=thin,left=thin,right=thin)

def build(fname, title, sub, color, rows, varcols, stagecols, extra, notes, var_tables, segs, fail_note, bins, timecol_key):
    HF=PatternFill("solid",fgColor=color)
    wb=Workbook(); S=wb.active; S.title="Summary"; T=wb.create_sheet("Tests"); NT=wb.create_sheet("Notes")
    # ---- Tests
    hdr=["Test #"]+[h for h,_,_ in varcols]+["Effective bounciness (e x 0.6)"]+[h for h,_ in stagecols]+[h for h,_,_ in extra]+["Result","Furthest stage","Stopped at u (mm)","Stopped at z (mm)","Note"]
    T.append(hdr)
    for c in T[1]: c.font=H; c.fill=HF; c.alignment=Alignment(wrap_text=True,horizontal="center",vertical="center"); c.border=BD
    T.row_dimensions[1].height=48
    nv=len(varcols); col_eff=nv+2; s0=col_eff+1; ns_=len(stagecols); x0=s0+ns_; nx=len(extra); rc=x0+nx
    L=lambda j: CL(j)
    last=len(rows)+1; final=L(s0+ns_-1)
    for i,r in enumerate(rows,start=2):
        ok=r[timecol_key] is not None
        vals=[i-1]+[r[k] for _,k,_ in varcols]+[f"=B{i}*Notes!$B$4"]+[r[k] for _,k in stagecols]+[r[k] for _,k,_ in extra]
        stage_f='"Start"'
        for j,(h,_) in enumerate(stagecols):
            stage_f=f'IF({L(s0+j)}{i}<>"","{STAGE_NAMES[fname][j]}",{stage_f})'
        vals+=[f'=IF({final}{i}="","FAIL","PASS")', "="+stage_f, None if ok else r["last"][0], None if ok else r["last"][2],
               "" if ok else fail_note]
        T.append(vals)
        for j,c in enumerate(T[i],start=1):
            c.font=BLUE if 2<=j<=nv+1 else N; c.border=BD; c.alignment=Alignment(horizontal="center")
            if s0<=j<x0: c.number_format="0.000"
            if j==col_eff: c.number_format="0.00"
            if x0<=j<rc: c.number_format=extra[j-x0][2]
            if j in (rc+2,rc+3): c.number_format="0.0"
        T.cell(i,rc+4).alignment=Alignment(horizontal="left")
    RES=L(rc)
    T.conditional_formatting.add(f"{RES}2:{RES}{last}",CellIsRule(operator="equal",formula=['"PASS"'],fill=PatternFill("solid",fgColor="C6EFCE"),font=Font(name=F,color="006100",bold=True)))
    T.conditional_formatting.add(f"{RES}2:{RES}{last}",CellIsRule(operator="equal",formula=['"FAIL"'],fill=PatternFill("solid",fgColor="FFC7CE"),font=Font(name=F,color="9C0006",bold=True)))
    for j in range(1,rc+5): T.column_dimensions[L(j)].width=11
    T.column_dimensions[L(rc+1)].width=16; T.column_dimensions[L(rc+4)].width=48
    T.freeze_panes="B2"
    R=lambda c: f"Tests!${c}$2:${c}${last}"
    # ---- Summary
    S.column_dimensions["A"].width=34
    for c in "BCDEF": S.column_dimensions[c].width=14
    S["A1"]=title; S["A1"].font=Font(name=F,bold=True,size=16,color=color)
    S["A2"]=sub; S["A2"].font=Font(name=F,italic=True,color="595959")
    def hrow(r,labels):
        for j,t in enumerate(labels): c=S.cell(r,1+j,t); c.font=H; c.fill=HF; c.border=BD; c.alignment=Alignment(horizontal="center",wrap_text=True)
    def put(r,c,v,fmt=None,bold=False):
        x=S.cell(r,c,v); x.font=B if bold else N; x.border=BD
        if fmt: x.number_format=fmt
        if c>1: x.alignment=Alignment(horizontal="center")
        return x
    hrow(4,["Key results","Value"])
    k=[("Total runs",f"=COUNTA({R('A')})","0"),("Runs that made it through",f'=COUNTIF({R(RES)},"PASS")',"0"),
       ("Success rate","=B6/B5","0.0%"),("Failed runs","=B5-B6","0"),
       ("Average time through section (s)",f"=AVERAGE({R(final)})","0.00"),("Fastest (s)",f"=MIN({R(final)})","0.00"),("Slowest (s)",f"=MAX({R(final)})","0.00")]
    for lab,colkey,fmt in KPI_EXTRA[fname]:
        j=[kk for _,kk,_ in extra].index(colkey); k.append((lab,f'=AVERAGEIF({R(RES)},"PASS",{R(L(x0+j))})',fmt))
    for i,(a,f,fm) in enumerate(k,start=5): put(i,1,a,bold=True); put(i,2,f,fm)
    S["B7"].font=Font(name=F,bold=True,color="006100",size=12)
    r0=5+len(k)+1
    hrow(r0,["Checkpoint (cumulative)","Runs reaching","Pass rate","Avg time (s)"])
    for j,(h,_) in enumerate(stagecols):
        i=r0+1+j; c=L(s0+j); put(i,1,f"{j+1}. {STAGE_NAMES[fname][j]}",bold=True); put(i,2,f"=COUNT({R(c)})","0"); put(i,3,f"=B{i}/$B$5","0.0%"); put(i,4,f"=AVERAGE({R(c)})","0.000")
    st_first=r0+1; st_last=r0+ns_
    g0=st_last+2; hrow(g0,["Part of the section","Avg duration (s)"])
    for j,lab in enumerate(segs):
        i=g0+1+j; put(i,1,lab,bold=True); put(i,2,f"=D{st_first}" if j==0 else f"=D{st_first+j}-D{st_first+j-1}","0.000")
    seg_last=g0+len(segs)
    rr=seg_last+2; vt_pos=[]
    for lab,colkey,vals,fmt in var_tables:
        c=L(2+[kk for _,kk,_ in varcols].index(colkey))
        hrow(rr,[lab,"Runs","Passed","Success %","Avg time (s)"])
        for j,v in enumerate(vals):
            i=rr+1+j; put(i,1,v,fmt,bold=True).alignment=Alignment(horizontal="left")
            put(i,2,f"=COUNTIF({R(c)},A{i})","0"); put(i,3,f'=COUNTIFS({R(c)},A{i},{R(RES)},"PASS")',"0"); put(i,4,f"=C{i}/B{i}","0.0%")
            put(i,5,f'=AVERAGEIFS({R(final)},{R(c)},A{i},{R(RES)},"PASS")',"0.000")
        vt_pos.append((lab,rr)); rr+=len(vals)+2
    h0=rr; hrow(h0,["Time through section (s)","From","To","Runs"])
    for j,(a,b) in enumerate(bins):
        i=h0+1+j; put(i,1,f"{a:.2f} - {b:.2f}",bold=True); put(i,2,a,"0.00"); put(i,3,b,"0.00"); put(i,4,f'=COUNTIFS({R(final)},">="&B{i},{R(final)},"<"&C{i})',"0")
    hend=h0+len(bins)
    def bar(title,ytitle,cats,data,anchor,pct=False,col=color,w=16,h=7.5):
        ch=BarChart(); ch.type="col"; ch.title=title; ch.y_axis.title=ytitle; ch.style=10
        ch.add_data(data,titles_from_data=True); ch.set_categories(cats); ch.legend=None
        ch.width=w; ch.height=h; ch.roundedCorners=False; ch.x_axis.delete=False; ch.y_axis.delete=False
        if pct: ch.y_axis.number_format="0%"; ch.y_axis.scaling.min=0; ch.y_axis.scaling.max=1.0
        s=ch.series[0]; s.graphicalProperties.solidFill=col; s.graphicalProperties.line.solidFill=col
        s.dLbls=DataLabelList(); s.dLbls.showVal=True
        for a in ("showSerName","showCatName","showLegendKey","showPercent"): setattr(s.dLbls,a,False)
        if pct: s.dLbls.numFmt="0.0%"
        ch.title.overlay=False; S.add_chart(ch,anchor)
    bar("Pass rate at each checkpoint","Runs reaching",Reference(S,min_col=1,min_row=st_first,max_row=st_last),Reference(S,min_col=3,min_row=r0,max_row=st_last),"H4",pct=True)
    bar("Average time in each part","Seconds",Reference(S,min_col=1,min_row=g0+1,max_row=seg_last),Reference(S,min_col=2,min_row=g0,max_row=seg_last),"H20",col="ED7D31")
    anchors=["H36","M36","H51","M51"]
    for (lab,rr_),a in zip(vt_pos,anchors):
        nvals=[len(v) for l,_,v,_ in var_tables if l==lab][0]
        bar(f"Success by {lab.split(' (')[0].lower()}","Success %",Reference(S,min_col=1,min_row=rr_+1,max_row=rr_+nvals),Reference(S,min_col=4,min_row=rr_,max_row=rr_+nvals),a,pct=True,col="70AD47",w=8,h=7)
    bar("Time-through-section distribution","Runs",Reference(S,min_col=1,min_row=h0+1,max_row=hend),Reference(S,min_col=4,min_row=h0,max_row=hend),"H66",col="5B9BD5")
    # ---- Notes
    NT.column_dimensions["A"].width=34; NT.column_dimensions["B"].width=100
    NT["A1"]="How these tests were run"; NT["A1"].font=Font(name=F,bold=True,size=14,color=color)
    NT["A3"]="Blue cells are simulation settings; change B4 to update the effective bounciness column."; NT["A3"].font=Font(name=F,italic=True,color="595959")
    NT["A4"]="Part bounciness (restitution)"; NT["A4"].font=B; NT["B4"]=0.6; NT["B4"].font=BLUE; NT["B4"].alignment=Alignment(horizontal="left")
    for i,(a,b) in enumerate(notes,start=5):
        NT.cell(i,1,a).font=B; x=NT.cell(i,2,b); x.font=N; x.alignment=Alignment(wrap_text=True,vertical="top"); NT.row_dimensions[i].height=32
    wb.save(fname); print("saved",fname)

STAGE_NAMES={
 "shae_section_tests.xlsx":["Turn 1 (right U-turn)","Turn 2 (left U-turn)","Hood -> Ian's hopper"],
 "antonio_section_tests.xlsx":["Bottom of drop / curve","Hits flag flap","Exit hood -> Group 2"]}
KPI_EXTRA={
 "shae_section_tests.xlsx":[("Avg speed leaving the hood (m/s)","exit_speed","0.00"),("Avg top speed (m/s)","max_speed","0.00")],
 "antonio_section_tests.xlsx":[("Avg flag raise (deg)","flag_deg","0.0"),("Avg speed out of the curve (m/s)","curve_speed","0.00"),("Avg exit speed (m/s)","exit_speed","0.00")]}
common=[("Simulator","Blender 5.3 rigid-body (Bullet), 120 frames/s, 40 substeps per frame. Printed parts are mesh colliders; marble 16 mm. Effective bounce = marble e x part restitution (B4)."),
        ("Variables (3 x 3 x 3 x 2 = 54)",None),
        ("Independent test","Only this section is being tested: the marble starts at the top of the section from rest, so earlier sections cannot affect the result. (Other parts were still on the board in the sim but the marble never touches them.)"),
        ("Limits","Simulation, not the real print. PLA texture, layer lines and screw-fit misalignment change friction and bounce; use these numbers to compare conditions, then test the printed parts.")]
sh=[dict(r) for r in D["shae"]]
cn=list(common); cn[1]=("Variables (3 x 3 x 3 x 2 = 54)","Marble bounciness 0.5 / 0.7 / 0.9; friction 0.2 / 0.4 / 0.6; start position in Shae's funnel 10 mm left / centre / 10 mm right; drop height 0 or +40 mm above the funnel.")
cn.insert(2,("Checkpoints","Turn 1 = marble reaches the right-hand U-turn; Turn 2 = reaches the left-hand U-turn; PASS = drops out of the hood into Ian's hopper (below the top row)."))
build("shae_section_tests.xlsx","Shae's Section - Simulation Results","Start funnel -> switchback pipe slide (2 U-turns) -> hood -> Ian's hopper. 54 independent runs.","3A8A4A",sh,
 [("Marble bounciness (e)","e",""),("Friction (mu)","mu",""),("Start offset (mm)","du",""),("Extra drop height (mm)","dz","")],
 [("Turn 1 reached (s)","turn1"),("Turn 2 reached (s)","turn2"),("Into Ian's hopper (s)","hood")],
 [("Speed leaving hood (m/s)","exit_speed","0.00"),("Top speed (m/s)","max_speed","0.00")],
 cn,[("Marble bounciness (e)","e",[0.5,0.7,0.9],"0.0"),("Friction (mu)","mu",[0.2,0.4,0.6],"0.0"),("Start offset (mm)","du",[-10,0,10],"0"),("Extra drop height (mm)","dz",[0,40],"0")],
 ["Start -> turn 1 (top run)","Turn 1 -> turn 2 (middle run)","Turn 2 -> hood (bottom run)"],"",
 [(1.85,1.95),(1.95,2.05),(2.05,2.15),(2.15,2.25),(2.25,2.35),(2.35,2.45)],"hood")
an=[dict(r) for r in D["antonio"]]
cn=list(common); cn[1]=("Variables (3 x 3 x 3 x 2 = 54)","Marble bounciness 0.5 / 0.7 / 0.9; friction 0.2 / 0.4 / 0.6; where the marble enters the catch funnel 4 mm left / centre / 4 mm right; drop height 0 or +40 mm above the catch.")
cn.insert(2,("Checkpoints","Curve = marble reaches the bottom of the drop and turns onto the track; Flap = the flag lever starts to lift (>10 deg); PASS = leaves the exit hood toward Group 2. The flag lever was given 0.5 s to settle before each marble was released."))
cn.append(("Failed run","Bounciness 0.7, friction 0.6, entering 4 mm left from +40 mm: the marble lifted the flag but stopped just past the flap (u 316 mm, z 130 mm). Re-run for 7.5 s to confirm it stays stuck. Same failure seen in the full-board tests - the track right after the flap is the weak spot."))
build("antonio_section_tests.xlsx","Antonio's Section - Simulation Results","Catch funnel -> long drop -> momentum curve -> flag flap -> exit hood -> Group 2. 54 independent runs.","2F5597",an,
 [("Marble bounciness (e)","e",""),("Friction (mu)","mu",""),("Catch offset (mm)","du",""),("Extra drop height (mm)","dz","")],
 [("Curve reached (s)","curve"),("Hit flag flap (s)","flap"),("Reached Group 2 (s)","exit")],
 [("Flag raise (deg)","flag_deg","0.0"),("Speed out of curve (m/s)","curve_speed","0.00"),("Exit speed (m/s)","exit_speed","0.00")],
 cn,[("Marble bounciness (e)","e",[0.5,0.7,0.9],"0.0"),("Friction (mu)","mu",[0.2,0.4,0.6],"0.0"),("Catch offset (mm)","du",[-4,0,4],"0"),("Extra drop height (mm)","dz",[0,40],"0")],
 ["Drop to the curve","Curve -> flag flap","Flap -> exit to Group 2"],"Stalled just past the flag flap (flag lifted, marble stopped); confirmed with a 7.5 s re-run",
 [(0.75,0.85),(0.85,0.95),(0.95,1.05),(1.05,1.15),(1.15,1.25),(1.25,1.35)],"exit")
