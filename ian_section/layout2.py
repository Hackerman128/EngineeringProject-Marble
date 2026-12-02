import math, numpy as np
IN=25.4; PW=558.8/3; PH=838.2/4; BASE=12.0; ROW=2
ROW_Z0=BASE+ROW*PH; ROW_Z1=ROW_Z0+PH
def hx(c,i): return c*PW+(PW-6*IN)/2+IN*i
def hz(j): return ROW_Z0+(PH-7*IN)/2+IN*j
# hopper
HOP_X=hx(2,4); HOP_HOLE_Z=hz(6)
# slide
SL_TOP=596.0; SL_ZC=585.0; SL_R=30.0; ALPHA=15.0; RAMP_END_X=338.0
cx=HOP_X-SL_R; a=math.radians(-(90-ALPHA))
CURVE_END=(cx+SL_R*math.cos(a), SL_ZC+SL_R*math.sin(a))
RAMP_L=(CURVE_END[0]-RAMP_END_X)/math.cos(math.radians(ALPHA))
RAMP_END=(RAMP_END_X, CURVE_END[1]-RAMP_L*math.sin(math.radians(ALPHA)))
THROAT_Z=HOP_HOLE_Z+15.0
def launch_v(eta, v0=0.0):
    dh=(THROAT_Z-RAMP_END[1])/1000
    v=math.sqrt(v0**2+eta*10/7*9.81*dh); al=math.radians(ALPHA)
    return (-v*math.cos(al), -v*math.sin(al))
if __name__=="__main__":
    print("row z",ROW_Z0,ROW_Z1,"hopper x",HOP_X,"hole z",HOP_HOLE_Z,"throat",THROAT_Z)
    print("curve end",np.round(CURVE_END,1),"ramp L",round(RAMP_L,1),"ramp end",np.round(RAMP_END,1))
    for eta in (0.7,0.85,1.0): print(eta, np.round(launch_v(eta),2), round(math.hypot(*launch_v(eta)),2))
