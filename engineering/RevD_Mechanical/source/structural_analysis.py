"""3D HEX8 solid FEM; N, mm, MPa, s. Ideal bonded frame, fixed underside.
CAD nominal dimensions; voxelized holes. Prescribed thermal field, not coupled CFD/FEA.
"""
from pathlib import Path
import numpy as np, json
from scipy.sparse import coo_matrix,diags
from scipy.sparse.linalg import splu,eigsh,LinearOperator
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from matplotlib.colors import Normalize
from matplotlib.cm import ScalarMappable
ROOT=Path(__file__).resolve().parents[1];DATA=ROOT/'data';FIG=ROOT/'figures'
MATS={'Invar 36':(141000,.29,8.05e-9,1.2e-6),'Al 6061-T6':(68900,.33,2.70e-9,23.6e-6)}
S=np.array([[-1,-1,-1],[1,-1,-1],[1,1,-1],[-1,1,-1],[-1,-1,1],[1,-1,1],[1,1,1],[-1,1,1]]);OFF=(S+1)//2
G=np.array(np.meshgrid(*[[-1/np.sqrt(3),1/np.sqrt(3)]]*3,indexing='ij')).reshape(3,-1).T

def axis(b,h):return np.concatenate([np.linspace(a,c,int(np.ceil((c-a)/h))+1)[:-1] for a,c in zip(b[:-1],b[1:])]+[np.array(b[-1:])])
def mesh(h):
 x=axis([45,70,110,215,285,390,430,455],h);y=axis([80,177.5,215,225,230,290,295,305,342.5,420],h);z=axis([80,100,410,428,455],h)
 a,b,c=np.meshgrid((x[1:]+x[:-1])/2,(y[1:]+y[:-1])/2,(z[1:]+z[:-1])/2,indexing='ij');base=c<100;posts=(c>=100)&(c<410)&(b>=230)&(b<=290)&(((a>=70)&(a<=110))|((a>=390)&(a<=430)));beam=(c>=410)&(a>=70)&(a<=430)&(b>=215)&(b<=305)
 for xx in [60,440]:
  for yy in [95,405]:base &= (a-xx)**2+(b-yy)**2>=4.25**2
 beam &= (a-250)**2+(b-260)**2>=15**2
 for xx in [190,310]:beam &= ~((c<428)&((a-xx)**2+(b-260)**2<8.1**2))
 ix=np.argwhere(base|posts|beam);ids=np.ravel_multi_index((ix[:,None,:]+OFF).transpose(2,0,1),(len(x),len(y),len(z)));u,inv=np.unique(ids,return_inverse=True);conn=inv.reshape(-1,8);p=np.column_stack(np.unravel_index(u,(len(x),len(y),len(z))));p=np.column_stack([x[p[:,0]],y[p[:,1]],z[p[:,2]]]);size=np.column_stack([np.diff(x)[ix[:,0]],np.diff(y)[ix[:,1]],np.diff(z)[ix[:,2]]]);return p,conn,size

def Dmat(E,nu):
 l=E*nu/((1+nu)*(1-2*nu));m=E/(2*(1+nu));D=np.zeros((6,6));D[:3,:3]=l;D[:3,:3]+=2*m*np.eye(3);D[3:,3:]=m*np.eye(3);return D

def BN(q,size):
 v=1+S*q;N=np.prod(v,axis=1)/8;g=np.column_stack([S[:,i]*v[:,(i+1)%3]*v[:,(i+2)%3]/(4*size[i]) for i in range(3)]);B=np.zeros((6,24));B[0,0::3]=g[:,0];B[1,1::3]=g[:,1];B[2,2::3]=g[:,2];B[3,0::3]=g[:,1];B[3,1::3]=g[:,0];B[4,1::3]=g[:,2];B[4,2::3]=g[:,1];B[5,0::3]=g[:,2];B[5,2::3]=g[:,0];return B,N

def weights(p,c,s,z,w,d):
 q=p[c[:,4:]].mean(1);mask=(np.abs(q[:,2]-z)<1e-8)&(abs(q[:,0]-250)<=w/2)&(abs(q[:,1]-260)<=d/2);ww=np.zeros(len(p));np.add.at(ww,c[mask,4:].ravel(),np.repeat(np.prod(s[mask,:2],axis=1)/4,4));return ww/ww.sum()

def solve(h,mat,modal=False,plots=False):
 E,nu,rho,alpha=MATS[mat];D=Dmat(E,nu);p,c,s=mesh(h);n=len(p);nd=3*n;ed=(c[:,:,None]*3+np.arange(3)).reshape(-1,24);vol=s.prod(1);fixed=np.flatnonzero(np.repeat(np.isclose(p[:,2],80),3));free=np.setdiff1d(np.arange(nd),fixed);temps={name:np.maximum(0,(p[:,2]-100)/355)*(4+delta*(p[:,0]-250)/320) for name,delta in [('thermal_sym',0),('thermal_4K',4),('thermal_0p5K',.5)]};keys=list(temps);ft=np.zeros((nd,len(keys)));mass=np.zeros(n);np.add.at(mass,c.ravel(),np.repeat(vol*rho/8,8));kvals=np.empty((len(c),24,24));groups,ig=np.unique(np.round(s,8),axis=0,return_inverse=True);Bs={}
 for i,ss in enumerate(groups):
  ii=np.flatnonzero(ig==i);dv=np.prod(ss)/8;ke=np.zeros((24,24));te=np.zeros((24,8))
  for q in G:
   B,N=BN(q,ss);ke+=B.T@D@B*dv;te+=np.outer(B.T@D@np.r_[np.ones(3)*alpha,np.zeros(3)],N)*dv
  kvals[ii]=ke;Bs[i]=BN(np.zeros(3),ss)[0]
  for j,k in enumerate(keys):np.add.at(ft[:,j],ed[ii].ravel(),(temps[k][c[ii]]@te.T).ravel())
 rows=np.repeat(ed,24,axis=1).ravel();cols=np.tile(ed,(1,24)).ravel();K=coo_matrix((kvals.ravel(),(rows,cols)),shape=(nd,nd)).tocsc();del rows,cols,kvals
 top=weights(p,c,s,455,70,70);bot=weights(p,c,s,100,180,165);dy=p[:,1]-np.dot(top,p[:,1]);mom=top*dy/np.dot(top,dy**2);f=np.zeros((nd,2));f[2::3,0]=50*(top-bot);f[:,1]=f[:,0];f[2::3,1]+=2600*mom
 load=np.column_stack([f,ft]);Kf=K[free][:,free].tocsc();lu=splu(Kf);u=np.zeros_like(load);u[free]=lu.solve(load[free]);res=K@u-load;rr=np.linalg.norm(res[free],axis=0)/np.maximum(np.linalg.norm(load[free],axis=0),1e-12)
 cases={};fields={};A=np.column_stack([np.ones(n),p[:,0]-250,p[:,1]-260]);sel=top>0;bsel=bot>0
 for j,name in enumerate(['coaxial','eccentric_proxy']+keys):
  U=u[:,j].reshape(-1,3);T=temps.get(name,np.zeros(n));stress=np.empty((len(c),6))
  for i in range(len(groups)):
   ii=np.flatnonzero(ig==i);strain=u[ed[ii],j]@Bs[i].T;strain[:,:3]-=alpha*T[c[ii]].mean(1)[:,None];stress[ii]=strain@D.T
  sx,sy,zz,txy,tyz,txz=stress.T;vm=np.sqrt(.5*((sx-sy)**2+(sy-zz)**2+(zz-sx)**2)+3*(txy*txy+tyz*tyz+txz*txz));disp=np.linalg.norm(U,axis=1)
  ct=np.linalg.lstsq(A[sel]*np.sqrt(top[sel,None]),U[sel]*np.sqrt(top[sel,None]),rcond=None)[0];cb=np.linalg.lstsq(A[bsel]*np.sqrt(bot[bsel,None]),U[bsel]*np.sqrt(bot[bsel,None]),rcond=None)[0];rot=np.array([ct[2,2],-ct[1,2],0]);tip=ct[0]+np.cross(rot,[0,0,-264])-cb[0]
  cases[name]={'max_displacement_um':float(disp.max()*1000),'max_element_center_von_mises_MPa':float(vm.max()),'mount_relative_z_um':float((ct[0,2]-cb[0,2])*1000),'mount_tilt_urad':float(np.linalg.norm(rot)*1e6),'tip_relative_xy_um':float(np.linalg.norm(tip[:2])*1000),'tip_relative_xyz_um':(tip*1000).tolist(),'relative_residual':float(rr[j]),'reaction_sum_N':res[:,j].reshape(-1,3).sum(0).tolist()};fields[name]=(U,vm)
 out={'material':mat,'target_mesh_mm':h,'nodes':n,'elements':len(c),'volume_mm3':float(vol.sum()),'frame_mass_kg':float(mass.sum()*1000),'top_force_N':float(f[2::3,0].clip(0).sum()),'net_force_N':float(f[2::3,0].sum()),'eccentric_couple_Nmm':float(np.dot(f[2::3,1]-f[2::3,0],p[:,1]-260)),'cases':cases}
 if modal:
  out['modal']={}
  for payload in [0,4]:
   mf=np.repeat(mass+payload/1000*top,3)[free];vals,vec=eigsh(Kf,k=4,M=diags(mf),sigma=0,which='LM',OPinv=LinearOperator(Kf.shape,matvec=lu.solve));out['modal'][str(payload)]={'Hz':(np.sqrt(vals)/(2*np.pi)).tolist(),'relative_eigen_residuals':[float(np.linalg.norm(Kf@vec[:,i]-vals[i]*(mf*vec[:,i]))/np.linalg.norm(Kf@vec[:,i])) for i in range(len(vals))]}
 if plots:
  faces=np.array([[0,1,2,3],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]]);allf=c[:,faces].reshape(-1,4);_,idx,count=np.unique(np.sort(allf,axis=1),axis=0,return_index=True,return_counts=True);idx=idx[count==1];polys=p[allf[idx]];owners=idx//6
  for name in ['coaxial','eccentric_proxy','thermal_4K']:
   U,vm=fields[name];fig=plt.figure(figsize=(10,4.5),layout='constrained')
   for i,(v,label) in enumerate([(np.linalg.norm(U[allf[idx]],axis=2).mean(1)*1000,'Displacement [um]'),(vm[owners],'von Mises [MPa] (cell centre)')]):
    ax=fig.add_subplot(1,2,i+1,projection='3d');norm=Normalize(0,max(v.max(),1e-12));pc=Poly3DCollection(polys,facecolors=plt.cm.viridis(norm(v)),edgecolors='none');ax.add_collection3d(pc);ax.set(xlim=(45,455),ylim=(80,420),zlim=(80,455),xlabel='X [mm]',ylabel='Y [mm]',zlabel='Z [mm]');ax.set_box_aspect((410,340,375));ax.view_init(23,-60);fig.colorbar(ScalarMappable(norm=norm,cmap='viridis'),ax=ax,shrink=.65,label=label,pad=.04)
   fig.suptitle(f'{mat} | {name.replace("_"," ")} | 3D solid FEM, undeformed geometry',fontsize=12);fig.savefig(FIG/(name+'.png'),dpi=150);plt.close(fig)
  np.savez_compressed(DATA/'fine_invar_fields.npz',nodes_mm=p,hex8=c,**{k+'_u_mm':v[0] for k,v in fields.items()},**{k+'_vm_MPa':v[1] for k,v in fields.items()})
 print(mat,h,n,len(c),[(k,round(v['mount_relative_z_um'],3),round(v['tip_relative_xy_um'],3),round(v['max_element_center_von_mises_MPa'],3)) for k,v in cases.items()],flush=True);return out
if __name__=='__main__':
 results=[]
 for h,m,mode,plot in [(15,'Invar 36',False,False),(9,'Invar 36',True,True),(9,'Al 6061-T6',True,False)]:
  results.append(solve(h,m,mode,plot));(DATA/'structural_results.json').write_text(json.dumps(results,indent=2))
