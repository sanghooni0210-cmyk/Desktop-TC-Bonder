# Desktop TC Bonder Rev. E — 자동 로딩 모듈 통합 교육용 모델

## 실행 방법
- `index.html` 또는 `HMI/TC_Bonder_RevE_HMI.html`을 Chrome / Edge에서 열면 됩니다. 인터넷 및 Python 설치가 필요하지 않습니다.
- `cad/TC_Bonder_RevE_full.step`: 106개 B-rep 솔리드로 구성된 전체 조립체. 로봇이 주차하고 기판/다이가 공급 트레이 위에 있는 초기 포즈입니다.
- `cad/TC_Bonder_RevE_loaded.step`: 시편 인계 완료, 로봇 주차 상태.
- `cad/TC_Bonder_RevE_internal.step`: 내부 컷어웨이. `*_substrate_loading.step`, `*_die_handoff.step`: 이송 작업 포즈. 작업 포즈에서 전면 도어 일부는 시각화를 위해 숨겼습니다.
- `cad/L_module.step`, `L_exploded.step`, `L01...L19` 개별 STEP: 자동 로딩 모듈. GLB는 뷰어용 메시입니다.
- `drawings/TC_Bonder_RevE_Drawing_Pack_A3.pdf`: 새 Rev E 3장 + 변경하지 않은 Rev D 12장(참고용)으로 구성한 합본. 새 전체 치수는 첫 장을 참조하세요.
- `documentation/BOM.csv`: 전체 부품 명세, `Loader_BOM.csv`: 로더만의 명세. `geometry_check.json`: 솔리드 유효성/STEP 재수입 개수 및 치수 검증.

최종 제출용 컬러 도면은 `drawings/TC_Bonder_V2_RevE_Drawing_Pack_A3_Final.pdf`입니다. 이전 도면은 참고용으로 유지합니다.

## 설계 변경
기존 Rev D 핵심 장비 86개 솔리드의 원본 형상을 유지했습니다. L 모듈 20개 솔리드(19종)를 추가하여 전체 106개 솔리드(83종)로 구성했습니다. 주차/닫힌 도어 기준 외접 치수 500 × 600 × 550 mm; 기존 장비 500 × 450 × 550 mm. 600 mm는 외접 치수만이며 도어 개방 및 유지보수 여유는 미포함입니다.

X축 레일·캐리지, Z축 마스트·캐리지, Y축 5단 이동 텔레스코픽 암, 대칭 에지 그리퍼, 기판/다이 공급 트레이. 목표 좌표(mm): 기판 공급 (120,-30,100), 다이 공급 (380,-30,99.5), 기판 안착 (250,260,190), 다이 인계 (250,260,271.5), 주차 (250,-30,210). X 작업 범위 260, Y 이동 290, Z 작업 범위 172 mm. Y 각 이동부의 길이는 78, 최대 이동 58, 겹침 20 mm의 개념 형상입니다. 구동 내부, 케이블, 체결, 구동 동기화, 그리퍼 액추에이터와 진공 인계 하드웨어는 상세 설계하지 않았습니다.

## HMI
Start: 5단계 로딩 애니메이션 → 기존 본딩 공정. 로딩 중 본딩 공정 시계는 0초이며 가상 온도/하중 모델은 실행하지 않습니다. Pause/Resume, Stop, Reset은 화면 연출 제어입니다. 즉시 계산은 로딩 연출을 생략하고 본딩 모델만 계산합니다. 기존 온도/하중/정렬 트렌드, 레시피, 알람, 가상 단면 검사, 품질 비교 및 Process Window 유지. 기존 열전달/제어 모델의 값은 변경하지 않았습니다. 초기 로더 포함 전체 메시 106개. 기존 안전 인터록은 본딩 모델에서만 유지하고 로딩 구간에는 새로운 안전 로직을 적용하지 않았습니다.

## 검증 범위 및 한계
- 개별 CAD 솔리드의 B-rep 유효성 및 전체 STEP 재수입 개수/외접 치수 확인. 새 로더와 장비의 간섭 검증, 구동 정밀도, 안전 인터록, 로딩 소요시간 계산은 요청 범위에서 제외했습니다.
- 전면 도어 개방 방식/구동/보호 영역은 미설계. 로딩 중 HMI는 전면 가드를 시각적으로 생략합니다. 로딩 궤적/그립/진공 인계는 개념 애니메이션이며 실제 접촉, 진공 센서 및 도어 개폐를 검증하지 않았습니다. 제작용 설계가 아닙니다.
- HMI는 Chromium에 HTML을 로드하여 Canvas 메시 경로로 테스트했습니다(실제 Windows 파일 열기 및 WebGL 경로 미검증). 기본 본딩 모델 349.1 s, max top 300.71 C, max bottom 150.83 C, max force 30.40 N; 기존 결과와 일치. 브라우저 테스트 및 기존 모델 회귀 결과는 HMI 폴더에 저장했습니다.
- 기존 열해석/구조해석은 `../../engineering/`에 원본 Rev D 자료로 보존했습니다. 로더를 포함한 새로운 열/구조 FEA 결과로 해석하면 안 됩니다.

## 재생성
CAD: `source/build_loader.py` (CadQuery, NumPy); `source/render_loader.py` (VTK, trimesh); `source/build_loader_drawings.py` (OCP, ReportLab, ezdxf). 기존 본딩 CAD 원본 생성 스크립트는 `source/build_cad.py`입니다. HMI: `HMI/source/build_html.py` (Python 기본 라이브러리). `model.js` 및 기존 품질 알고리즘 유지, `loader.js` 및 `loader_mesh.js` 추가. 본딩 모델 회귀 테스트는 Node.js 필요. Windows Python 3.15에서 CAD 생성 라이브러리 호환 여부는 확인하지 않았으나 완성된 STEP/HTML 실행에 Python은 필요하지 않습니다.
