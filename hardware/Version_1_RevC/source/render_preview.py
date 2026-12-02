"""Off-screen render of actual CAD solids (no generative image). Optional vtk + Pillow."""
from build_cad import *
import vtk
from PIL import Image,ImageDraw,ImageFont
from vtk.util.numpy_support import numpy_to_vtk,numpy_to_vtkIdTypeArray
import numpy as np
OUT=ROOT/'documentation'
def actor(s,color):
 vs,tri=s.tessellate(.45,.12);a=np.array([(v.x,v.y,v.z) for v in vs],dtype=np.float64);t=np.array(tri,dtype=np.int64);points=vtk.vtkPoints();points.SetData(numpy_to_vtk(a,deep=True));cells=vtk.vtkCellArray();cells.SetData(numpy_to_vtkIdTypeArray(np.arange(0,3*(len(t)+1),3,dtype=np.int64),deep=True),numpy_to_vtkIdTypeArray(t.ravel(),deep=True));pd=vtk.vtkPolyData();pd.SetPoints(points);pd.SetPolys(cells);n=vtk.vtkPolyDataNormals();n.SetInputData(pd);n.ComputeCellNormalsOn();n.ComputePointNormalsOff();n.Update();m=vtk.vtkPolyDataMapper();m.SetInputConnection(n.GetOutputPort());act=vtk.vtkActor();act.SetMapper(m);p=act.GetProperty();p.SetColor(*color[:3]);p.SetOpacity(color[3] if len(color)>3 else 1);p.SetAmbient(.30);p.SetDiffuse(.78);p.SetSpecular(.2);p.SetSpecularPower(25);return act

def render(names,filename,focal,pos,scale):
 r=vtk.vtkRenderer();r.SetBackground(.94,.96,.97);r.SetUseDepthPeeling(True);r.SetMaximumNumberOfPeels(100);r.SetOcclusionRatio(.02)
 for name in names:r.AddActor(actor(P[name],C[meta[name]['color']]))
 win=vtk.vtkRenderWindow();win.SetOffScreenRendering(1);win.SetAlphaBitPlanes(1);win.SetMultiSamples(0);win.AddRenderer(r);win.SetSize(1100,1050)
 cam=r.GetActiveCamera();cam.SetPosition(*pos);cam.SetFocalPoint(*focal);cam.SetViewUp(0,0,1);cam.ParallelProjectionOn();cam.SetParallelScale(scale);r.ResetCameraClippingRange();win.Render();cap=vtk.vtkWindowToImageFilter();cap.SetInput(win);cap.Update();writer=vtk.vtkPNGWriter();writer.SetFileName(str(OUT/filename));writer.SetInputConnection(cap.GetOutputPort());writer.Write();win.Finalize()
if __name__=='__main__':
 render(list(P),'CAD_full_render.png',(280,270,286),(1050,-1050,865),400)
 render([n for n in P if meta[n]['group'] not in ('Enclosure','Guard')],'CAD_internal_render.png',(280,329,317),(1000,-850,780),305)
