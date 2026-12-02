"""Read-only CAD checks and reconstructed regression tests for Rev D.
Does not regenerate or overwrite the original CAD, drawings or geometry_check.json.
"""
import json, sys
from pathlib import Path
import ezdxf
import build_cad as b


def volume(a, c):
    return round(a.intersect(c).Volume(), 6)


def main():
    step = b.cq.importers.importStep(str(b.CAD / 'TC_Bonder_RevD_full.step')).val()
    dims = step.BoundingBox()
    tests = {'home': b.P, 'alignment': b.pose(v=105), 'bonding': b.pose(z=80)}
    tests.update({f'vision_{v}': b.pose(v=v) for v in range(0, 106, 15)})
    tests.update({f'z_{z}': b.pose(z=z) for z in range(0, 81, 10)})
    tests.update({f'stage_{x}_{y}_{t}': b.pose(dx=x,dy=y,theta=t) for x,y,t in [(-25,-25,-5),(-25,25,5),(25,-25,5),(25,25,-5)]})
    collisions = {}
    for name, pose in tests.items():
        result = b.overlaps(pose)
        collisions[name] = result
        print(f'{name:24s} {"PASS" if not result else "FAIL"} {result}', flush=True)
    # Reconstruct only the old geometry described in README, not an archived old CAD revision.
    rows = []
    def record(name, a, c, ref, part):
        before, after = volume(a, part), volume(c, part)
        rows.append({'case':name,'pose':ref,'before_mm3':before,'after_mm3':after,'pass':before>0.001 and after<=0.001})
    for k in ('E13_0','E13_1'):
        record('hinge / '+k, b.box(0,0,80,30,30,440), b.P['E06_0'], 'home', b.P[k])
    p = b.pose(z=80)
    record('lower limit sensor / crosshead', p['Z06_1'].translate((-10,0,0)), p['Z06_1'], 'Z=80 mm', p['Z05'])
    p = b.pose(v=45)
    for k in ('V06','V07_1'):
        record('left guide / '+k, b.cyl(190,260,245,16,183), p['Z03_0'], 'vision travel=45 mm', p[k])
    dxf = {p.name:len(ezdxf.readfile(p).audit().errors) for p in sorted((b.ROOT/'drawings').glob('*.dxf'))}
    sizes = [dims.xlen,dims.ylen,dims.zlen]
    step_solids = step.Solids()
    passed = (len(b.P)==86 and all(s.isValid() for s in b.P.values()) and len(step_solids)==86 and all(s.isValid() for s in step_solids) and all(abs(x-y)<1e-5 for x,y in zip(sizes,[500,450,550])) and not any(collisions.values()) and len(dxf)==24 and not any(dxf.values()) and all(r['pass'] for r in rows))
    report = {'python':sys.version,'cadquery':b.cq.__version__,'model_solids':len(b.P),'model_valid':all(s.isValid() for s in b.P.values()),'step_solids':len(step_solids),'step_valid':all(s.isValid() for s in step_solids),'step_bbox_mm':sizes,'pose_count':len(tests),'positive_volume_overlaps_mm3':collisions,'dxf_audit_errors':dxf,'reconstructed_regression_tests':rows,'scope':'Nominal discrete rigid poses. Reconstructed old features, not archived history. No thermal, mechanical, electrical or physical qualification.','overall_pass':passed}
    for r in rows:
        print(f"{r['case']}: {r['before_mm3']:.4f} -> {r['after_mm3']:.4f} mm^3; {'PASS' if r['pass'] else 'FAIL'}")
    output = b.DOC/'verification_replay.json'
    output.write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(f'STEP: {len(step_solids)} solids, {sizes} mm; DXF: {len(dxf)} files; poses: {len(tests)}')
    print('OVERALL:', 'PASS' if passed else 'FAIL', '\nReport:',output)
    return 0 if passed else 1

if __name__=='__main__':
    sys.exit(main())
