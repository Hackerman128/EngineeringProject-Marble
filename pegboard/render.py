import trimesh, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
def show(ax, path, elev, azim, color, title):
    m = trimesh.load(path)
    if len(m.faces) > 60000:
        m = m.simplify_quadric_decimation(face_count=60000) if hasattr(m,'simplify_quadric_decimation') else m
    tris = m.vertices[m.faces]
    n = m.face_normals
    light = np.array([0.4,-0.6,0.7]); light/=np.linalg.norm(light)
    shade = 0.35+0.65*np.clip(n@light,0,1)
    cols = np.outer(shade, color)
    ax.add_collection3d(Poly3DCollection(tris, facecolors=cols, edgecolor='none'))
    mn, mx = m.bounds; c=(mn+mx)/2; r=(mx-mn).max()/2
    ax.set_xlim(c[0]-r,c[0]+r); ax.set_ylim(c[1]-r,c[1]+r); ax.set_zlim(c[2]-r,c[2]+r)
    ax.view_init(elev, azim); ax.set_axis_off(); ax.set_title(title)
fig = plt.figure(figsize=(14,10))
show(fig.add_subplot(221,projection='3d'),'out/pegboard_assembly.stl',15,-60,np.array([.8,.8,.82]),'Assembly (front)')
show(fig.add_subplot(222,projection='3d'),'out/pegboard_assembly.stl',20,120,np.array([.8,.8,.82]),'Assembly (back)')
show(fig.add_subplot(223,projection='3d'),'out/plate.stl',60,-120,np.array([.85,.85,.85]),'Plate (back, as printed)')
show(fig.add_subplot(224,projection='3d'),'out/foot.stl',35,-50,np.array([.3,.5,.85]),'Foot')
plt.tight_layout(); plt.savefig('preview.png',dpi=90)
