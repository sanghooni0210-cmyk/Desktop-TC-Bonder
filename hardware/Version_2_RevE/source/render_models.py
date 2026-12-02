"""Render and mesh-export the exact CAD geometry. Requires vtk, numpy, trimesh."""
from build_cad import *
import vtk,numpy as np,trimesh
from vtk.util.numpy_support import numpy_to_vtk,numpy_to_vtkIdTypeArray
from PIL import Image,ImageDraw,ImageFont
IMG=ROOT/'images';IMG.mkdir(exist_ok=True)
def mesh(s):
 vs,t=s.tessellate(.18,.13);return np.array([(v.x,v.y,v.z) for v in vs],dtype=np.float64),np.array(t,dtype=np.int64)
def actor(s,color):
 a,t=mesh(s);pts=vtk.vtkPoints();pts.SetData(numpy_to_vtk(a,deep=True));cells=vtk.vtkCellArray();cells.SetData(numpy_to_vtkIdTypeArray(np.arange(0,3*(len(t)+1),3,dtype=np.int64),deep=True),numpy_to_vtkIdTypeArray(t.ravel(),deep=True));pd=vtk.vtkPolyData();pd.SetPoints(pts);pd.SetPolys(cells);norm=vtk.vtkPolyDataNormals();norm.SetInputData(pd);norm.ComputeCellNormalsOn();norm.ComputePointNormalsOff();norm.Update();mapper=vtk.vtkPolyDataMapper();mapper.SetInputConnection(norm.GetOutputPort());a=vtk.vtkActor();a.SetMapper(mapper);p=a.GetProperty();p.SetColor(*color[:3]);p.SetOpacity(color[3] if len(color)>3 else 1);p.SetAmbient(.24);p.SetDiffuse(.78);p.SetSpecular(.19);p.SetSpecularPower(26);return a
def render(sh,fn,angle=(1,-1,.8),size=(1650,1370)):
 r=vtk.vtkRenderer();r.SetBackground(.955,.968,.978);r.SetUseDepthPeeling(True);r.SetMaximumNumberOfPeels(100);r.SetOcclusionRatio(.01)
 for k,s in sh.items():r.AddActor(actor(s,COL[M[k]['color']]))
 # fit to actual projected vertices, so the exploded layout stays centered
 d=np.array(angle,dtype=float);d/=np.linalg.norm(d);u=np.cross(np.array([0,0,1.]),d);u/=np.linalg.norm(u);v=np.cross(d,u)
 verts=np.concatenate([mesh(s)[0] for s in sh.values()]);p=np.stack([verts@u,verts@v,verts@d],axis=1);lo=p.min(0);hi=p.max(0);center=(lo+hi)/2;focal=u*center[0]+v*center[1]+d*center[2];sc=max((hi[1]-lo[1])/2,(hi[0]-lo[0])/2*size[1]/size[0])*1.10
 w=vtk.vtkRenderWindow();w.SetOffScreenRendering(1);w.SetAlphaBitPlanes(1);w.SetMultiSamples(0);w.AddRenderer(r);w.SetSize(*size);cam=r.GetActiveCamera();cam.SetPosition(*(focal+d*max(2000,sc*5)));cam.SetFocalPoint(*focal);cam.SetViewUp(0,0,1);cam.ParallelProjectionOn();cam.SetParallelScale(sc);r.ResetCameraClippingRange();w.Render();cap=vtk.vtkWindowToImageFilter();cap.SetInput(w);cap.Update();wr=vtk.vtkPNGWriter();wr.SetFileName(str(IMG/fn));wr.SetInputConnection(cap.GetOutputPort());wr.Write();w.Finalize()
def glb(sh,fn):
 scene=trimesh.Scene()
 for k,s in sh.items():
  a,t=mesh(s);color=COL[M[k]['color']];rgba=[int(q*255) for q in color[:3]]+[int(color[3]*255) if len(color)>3 else 255];m=trimesh.Trimesh(vertices=a/1000,faces=t,process=False);m.visual.face_colors=rgba;scene.add_geometry(m,node_name=k+'_'+M[k]['name'].replace(' ','_'),geom_name=k)
 # glTF convention Y up; CAD Z up => rotate -90 degrees about X
 scene.apply_transform(trimesh.transformations.rotation_matrix(-math.pi/2,[1,0,0]));(CAD/fn).write_bytes(scene.export(file_type='glb'))
if __name__=='__main__':
 jobs=[('01_full_assembly.png',P),('02_internal_assembly.png',shapes_for(INTERNAL)),('03_overall_exploded.png',shapes_for(ALL,{k:OFF_ALL[M[k]['group']] for k in ALL})),('04_upper_head_exploded.png',shapes_for(names('H'),offsets_for('H'))),('05_stage_exploded.png',shapes_for(names('S'),offsets_for('S'))),('06_Z_axis_exploded.png',shapes_for(names('Z'),offsets_for('Z'))),('07_vision_exploded.png',shapes_for(names('V'),offsets_for('V'))),('08_enclosure_exploded.png',shapes_for(names('E'),offsets_for('E'))),('09_precision_frame_exploded.png',shapes_for(names('F'),offsets_for('F'))),('10_alignment_pose.png',shapes_for(INTERNAL,base=pose(v=105))),('11_bonding_pose.png',shapes_for(INTERNAL,base=pose(z=80)))]
 for fn,sh in jobs:render(sh,fn);print(fn,flush=True)
 for fn,sh in [('TC_Bonder_RevD_full.glb',P),('TC_Bonder_RevD_internal.glb',shapes_for(INTERNAL)),('TC_Bonder_RevD_exploded.glb',jobs[2][1])]:glb(sh,fn)
