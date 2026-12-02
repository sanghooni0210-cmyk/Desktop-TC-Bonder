from pathlib import Path
s=Path(__file__).resolve().parent
code='\n'.join((s/n).read_text(encoding='utf-8') for n in ['model.js','quality.js','mesh.js','loader_mesh.js','loader.js','fallback_images.js','viewer.js','canvas_viewer.js','hmi.js','quality_ui.js','inspection.js','inspection_ui.js'])
(s.parent/'TC_Bonder_RevE_HMI.html').write_text((s/'index.template.html').read_text(encoding='utf-8').replace('<!-- SCRIPTS -->','<script>\n'+code+'\n</script>'),encoding='utf-8')
