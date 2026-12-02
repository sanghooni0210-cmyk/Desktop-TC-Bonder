"""Standard library mechanical and optical sizing. No actual COTS qualification implied."""
from pathlib import Path
import json,math,csv
ROOT=Path(__file__).resolve().parents[1];D=ROOT/'data';r=json.loads((D/'structural_results.json').read_text());iv=r[1];al=r[2];cad=json.loads((D/'cad_volume_check.json').read_text());v=json.loads((D/'thermal_cad_volumes.json').read_text());g=9.81
# Motion: preliminary conservative bidirectional thrust envelope; gravity aids pressing, opposes lift.
m=2.5;acc=.5;fr=10;F=50;sf=2;lead=.002;eta=.9;speed=.02;design=F+m*g+fr+m*acc;rating=180
motion={'moving_mass_assumed_kg':m,'crosshead_mass_kg':cad['Z05_Moving_crosshead.step']['volume_mm3']*7.85e-6,'gravity_N':m*g,'acceleration_m_s2':acc,'friction_assumed_N':fr,'conservative_peak_N':design,'design_thrust_N':design*sf,'candidate_thrust_min_N':rating,'internal_screw_lead_assumed_mm':2,'screw_efficiency_assumed':eta,'motor_torque_at_candidate_thrust_Nm':rating*lead/(2*math.pi*eta),'motor_speed_rpm':speed/lead*60,'mechanical_input_power_W':rating*speed/eta,'brake_hold_min_N':2*m*g,'nominal_travel_mm':80,'recommended_actuator_stroke_mm':90,'guide_crosshead_end_margin_mm':1,'encoder_counts_assumed_per_rev':16384,'nominal_motor_increment_um':2e3/16384,'load_cell_nominal_N':100,'adc_16bit_nominal_N_per_count':100/65536,'contact_pressure_MPa_at_1_30_50N':[.01,.3,.5]}
# Guide shafts: 2 identical cantilevers sharing lateral force, ideal clamp at z410; longest lever to z255.
E=200000;d=16;L=155;I=math.pi*d**4/64;J=math.pi*d**4/4; # J here area for compression; rename below
lat1=.5*L**3/(3*E*I)*1000;slope=.5*L**2/(2*E*I)*1e6
motion['guide']={'diameter_mm':d,'centres_mm':120,'unsupported_worst_mm':L,'second_moment_mm4':I,'two_guide_deflection_um_per_total_lateral_N':lat1,'slope_urad_per_total_lateral_N':slope,'lateral_force_for_0p19um_N':.19/lat1,'envelope_radial_clearance_um':(16.2-16)/2*1000,'axial_buckling_note':'Guides are not primary axial load path.'}
# Vacuum: conservative bore area rather than sealed face. Use pressure differential 60 kPa, vertical disturbance 2 m/s2.
pressure=60000;die_mass=10*10*1*2330e-9;sub_mass=38*38*2*2000e-9
motion['vacuum']={}
for name,diam,mass in [('die',1.5,die_mass),('substrate',2,sub_mass)]:
 force=pressure*math.pi*(diam/1000)**2/4;motion['vacuum'][name]={'mass_g':mass*1000,'port_diameter_mm':diam,'vacuum_force_N':force,'vertical_load_N':mass*(g+2),'vertical_safety_factor':force/(mass*(g+2)),'lateral_capacity_N_mu0p3':.3*force,'lateral_inertia_N_at_2m_s2':mass*2}
# Optical design: radial per mark localization bound, independent upper/lower image coordinate registration.
pix=2.74;mag=1;npix=4096;base=8000;radius=math.sqrt(2)*5000
opt={'sensor_pixels':[npix,npix],'pixel_pitch_um_assumed':pix,'magnification_assumed':mag,'object_pixel_um':pix/mag,'field_of_view_mm':npix*pix/mag/1000,'fiducial_spacing_mm':8,'die_corner_radius_um':radius,'NA_assumed':.1,'rayleigh_um_at_550nm':.61*.55/.1,'cases':{}}
for name,sub in [('initial',.05),('improved_target',.02)]:
 e=pix/mag*sub;rel=2*e;theta=2*rel/base;edge=radius*theta
 opt['cases'][name]={'radial_error_px_per_mark_per_camera':sub,'relative_mark_um':rel,'theta_bound_urad':theta*1e6,'theta_edge_um':edge,'vision_combined_worst_um':rel+edge}
alloc={'vision_combined':.31,'XY stage radial repeatability':.15,'theta stage edge':.10,'calibration':.15,'thermal drift':.10,'guide and Abbe':.19};opt['budget_um']=alloc;opt['budget_sum_um']=sum(alloc.values());opt['initial_total_um']=opt['cases']['initial']['vision_combined_worst_um']+sum(alloc.values())-alloc['vision_combined'];opt['improved_total_um']=opt['cases']['improved_target']['vision_combined_worst_um']+sum(alloc.values())-alloc['vision_combined'];opt['theta_stage_target_urad']=.1/radius*1e6;opt['theta_stage_target_deg']=math.degrees(.1/radius);opt['frame_only_thermal_0p5K_um']=iv['cases']['thermal_0p5K']['tip_relative_xy_um'];opt['frame_only_asymmetry_limit_K_for_0p10um']=.1/iv['cases']['thermal_4K']['tip_relative_xy_um']*4;opt['abbe_theta_target_urad_for_0p19um_at_80mm']=.19/80000*1e6
# Free expansion sensitivities, NOT actual temperature fields or full stack displacement.
motion['axial_thermal_sensitivity_um']={'upper_Cu_12mm_375K':12*16.9e-6*375*1000,'tool_steel_8mm_375K':8*12e-6*375*1000,'lower_Al_22mm_175K':22*23.6e-6*175*1000}
for a in r:a['mesh_volume_difference_percent']=100*(a['volume_mm3']/cad['F_module.step']['volume_mm3']-1)
summary={'frame_CAD_mass_kg':cad['F_module.step']['volume_mm3']*8.05e-6,'mesh_volume_difference_percent_fine':r[1]['mesh_volume_difference_percent'],'coaxial_displacement_change_percent_coarse_to_fine':100*(iv['cases']['coaxial']['mount_relative_z_um']/r[0]['cases']['coaxial']['mount_relative_z_um']-1),'eccentric_tip_change_percent_coarse_to_fine':100*(iv['cases']['eccentric_proxy']['tip_relative_xy_um']/r[0]['cases']['eccentric_proxy']['tip_relative_xy_um']-1),'coaxial_stress_change_percent_coarse_to_fine':100*(iv['cases']['coaxial']['max_element_center_von_mises_MPa']/r[0]['cases']['coaxial']['max_element_center_von_mises_MPa']-1),'thermal_drift_reduction_percent_vs_al':100*(1-iv['cases']['thermal_4K']['tip_relative_xy_um']/al['cases']['thermal_4K']['tip_relative_xy_um'])}
(D/'motion_precision_results.json').write_text(json.dumps({'motion':motion,'optics':opt,'summary':summary},indent=2,ensure_ascii=False))
with (D/'structural_summary.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['material','mesh_mm','case','max_disp_um','peak_cell_vm_MPa','relative_z_um','mount_tilt_urad','tip_XY_um','residual']);
 for a in r:
  for k,x in a['cases'].items():w.writerow([a['material'],a['target_mesh_mm'],k,x['max_displacement_um'],x['max_element_center_von_mises_MPa'],x['mount_relative_z_um'],x['mount_tilt_urad'],x['tip_relative_xy_um'],x['relative_residual']])
print(json.dumps({'motion':motion,'optics':opt,'summary':summary},indent=2))
