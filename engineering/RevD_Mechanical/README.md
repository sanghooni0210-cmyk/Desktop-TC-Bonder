# Desktop TC Bonder Rev. D | Structural FEA & precision sizing

This package is an AI-assisted engineering screening study, not a physical test or fabrication approval. Existing Rev. D CAD and HMI remain unchanged.

## Reproduction
- `source/extract_cad_volumes.py`: optional CadQuery import of the two supplied STEP files; `data/cad_volume_check.json` is already supplied.
- `source/structural_analysis.py`: NumPy, SciPy and Matplotlib; actual 3-D HEX8 finite element analysis, 8-point Gauss quadrature, linear elastic isotropic material, prescribed temperatures. Rebuilds `structural_results.json`, `fine_invar_fields.npz`, and three contours. Set OPENBLAS_NUM_THREADS=1 if desired.
- `source/motion_precision.py`: Python standard library only; reads the supplied JSON files and computes motion, vacuum and precision sizing. Run directly using IDLE on Python 3.15.2; results are written to `data/`. Actual Python 3.15.2 execution not tested.
- `source/plot_summary.py`: NumPy and Matplotlib; generates comparison figures.
- `source/build_report.py`: ReportLab and Pillow; Korean Nanum fonts (Linux paths, change locally if necessary). PDF is already built.

Run the scripts in the order above, or use the supplied JSON files without installing dependencies. The numerical solver was executed using Python 3.13 in Linux. No ANSYS software was used. The two STEP files are from the Rev D CAD package; thermal CAD volume metadata is copied from the prior thermal package. Dimensions are taken from the actual Rev D CAD generator: F01 410×340×20, F02 40×60×310 (2), F03 360×90×45, D30 through bore and D16.2 blind bores, stage and actuator patches as documented. The FEM mesh uses nominal CAD dimensions with cell-centre voxel approximation of holes; the bolted joints are perfectly tied and all base underside DOFs fixed. Contours show the undeformed geometry; stress is evaluated at element centres (not peak bolt or contact stresses).

## Assumptions and limits
- Frame stress is computed under the internal 50 N bonding reaction pair only; eccentric proxy applies an additional 2.6 N m couple to the *same Rev D* frame, not actual Rev C geometry. No gravity, acceleration, joint slip, screw or tool contact in this static model. Modal analysis uses lumped mass and optional 4 kg top mass (assumed). Actual natural frequency requires whole assembly and mount conditions.
- Prior thermal analysis estimates cold plate near 31–34 C, but did not calculate a frame temperature field. The present prescribed field ramps from zero rise at Z100 to nominal 4 K mean rise at Z455, with lateral differences of 0, 4 or 0.5 K between X90 and X410 at Z455. This is a sensitivity analysis, not a coupled thermal solution. XY error is estimated at a hypothetical rigid tip 264 mm below mounting plane relative to lower stage mounting patch; no stage/head compliance or thermal expansion included in that XY metric.
- A 9 mm target mesh versus 15 mm mesh was tested. Stress is mesh sensitive, and these results are not strength certification. CAD mass of Invar frame alone is about 45.8 kg; bench/load capacity and weight reduction require review.
- COTS actuator, guide, camera, lens, stage and sensor models are not selected/qualified. Thrust, pixel, encoder and vacuum values are proposed requirements or assumptions. The 80 mm nominal approach exhausts travel and leaves 1 mm crosshead-to-guide-end margin; usable overtravel requires mechanical revision. Actual precision must be measured. The HMI is an idealized model with 0.1 s time step, not validated embedded 10 ms hardware control.
- Worst-case error budget is a design allocation, not measured accuracy. Initial 0.05 pixel assumed radial localization fails 1 µm; 0.02 pixel is a demanding proposed target and all other allocations must be independently achieved. FOV/NA/working distance and two-camera registration remain unverified. No claim of ±1 µm achieved.

## References
- Carpenter Technology, INVAR 36 technical datasheet: https://carpentertechnology.com/hubfs/7407324/Material%20Saftey%20Data%20Sheets/Invar%2036.pdf (annealed elastic modulus).
- Sandmeyer Steel, SSC INVAR 36 specification: https://www.sandmeyersteel.com/wp-content/uploads/SSC-INVAR-36.pdf (density/CTE; model uses nominal 8050 kg/m³, 1.2 ppm/K near ambient).
- ASM/MatWeb, Aluminum 6061-T6: https://asm.matweb.com/search/SpecificMaterial.asp?bassnum=MA6061T6 (typical E, density, CTE).
- NI, Vision Image Acquisition System Concepts: https://www.ni.com/en/support/documentation/supplemental/06/ni-vision-image-acquisition-system-concepts.html (FOV/pixel sampling concepts; numerical camera design values are assumptions).
