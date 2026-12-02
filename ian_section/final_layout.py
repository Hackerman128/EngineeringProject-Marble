"""Final layout, board frame of the Rev A pegboard (mm): X right, Z up, Y out of the front face.
Section lives in plate row 2 (z 431.1 - 640.65), all three columns."""
import math, numpy as np
IN=25.4; PW=558.8/3; PH=838.2/4; BASE=12.0; ROW=2
ROW_Z0=BASE+ROW*PH; ROW_Z1=ROW_Z0+PH
def hx(c,i): return c*PW+(PW-6*IN)/2+IN*i
def hz(j): return ROW_Z0+(PH-7*IN)/2+IN*j
BALL_R=8.0
# hopper (catch from partner)
HOP_X=hx(2,4); HOP_HZ=hz(6)
HOP=dict(mouth_r=30.0, throat_r=11.0, throat_dz=15.0, tube_bot_dz=-8.0)
# slide ball-centre path
SL_TOP=589.0; SL_ZC=583.0; SL_R=25.0; SLOPE=9.0
_a=math.radians(-(90-SLOPE)); CURVE_END=(HOP_X-SL_R+SL_R*math.cos(_a), SL_ZC+SL_R*math.sin(_a))
X_FE=245.0
Z_E=CURVE_END[1]-(CURVE_END[0]-X_FE)*math.tan(math.radians(SLOPE))
X_D=X_FE-9.0; Z_CE=Z_E-25.0
SPLIT_X=hx(1,0)+ (PW-6*IN)/2 + 6*IN  # = right edge of column 1 plate (372.53)
SPLIT_X=2*PW
# cube
CUBE_S=40.0; CUBE_TH=30.0
_n=np.array([-math.sin(math.radians(CUBE_TH)),math.cos(math.radians(CUBE_TH))])
CUBE_C=tuple(np.array([X_D+6.0,483.0])-_n*CUBE_S/2)   # from sim5/sim6 (hood drop)
# exit funnel
EXIT=dict(x=178.0, top=466.0, mouth_r=44.0, throat_r=10.0)
EXIT["throat"]=EXIT["top"]-(EXIT["mouth_r"]-EXIT["throat_r"])
if __name__=="__main__":
    print("row",round(ROW_Z0,1),round(ROW_Z1,1)); print("curve end",np.round(CURVE_END,1),"ramp end z",round(Z_E,1),"chute exit",round(Z_CE,1))
    print("cube centre",np.round(CUBE_C,1)); print("exit funnel",{k:round(v,1) for k,v in EXIT.items()})
    print("hopper mouth top",round(HOP_HZ+HOP["throat_dz"]+HOP["mouth_r"]-HOP["throat_r"],1))

# hood: ball-centre arc that turns the marble from the ramp heading to straight down on x = X_D
HOOD_RC=20.0
