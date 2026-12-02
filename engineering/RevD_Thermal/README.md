# Rev. D thermal engineering analysis

교육용 TC Bonder Rev. D의 열적 설계 검토. 기존 CAD/HMI는 변경하지 않았다. 실제 시험이나 제작 인증이 아닌 예비 수치 해석이다.

## 결과 파일
- `TC_Bonder_RevD_Thermal_Report.pdf`: 한글 해석 보고서.
- `figures/`: 3D FVM 셀 온도, 단면/작업면 분포, HMI 온도 응답, E109 원인, 열적 운전 가능 영역.
- `data/thermal_results.json`: 계산값, 수치 검증, 격자 비교.
- `data/*_cells.csv`: 3D 셀 중심 좌표 및 온도, 각 fine grid.
- `data/hmi_runs.json`, `data/*.csv`: 기존 HMI 모델을 동일 입력으로 재실행한 공정 기록.
- `data/hmi_capacity_sensitivity.json`: 열용량만 바꿔 재실행한 민감도 분석. 기존 HMI는 수정하지 않았다.
- `data/cad_volumes.json`: Rev D CAD ZIP에 들어 있는 개별 STEP의 순체적(실제로 CadQuery로 읽어 계산).

## 재현 방법
이미 모든 결과를 생성해 제공하므로 실행 필수 아님. Node.js 설치 환경에서 `node source/run_hmi.js`, `node source/capacity_sensitivity.js`를 실행하면 추가 JS 패키지 없이 HMI 계산을 재현한다. 공간 분포의 경우 NumPy/SciPy/Matplotlib이 설치된 Python 환경에서 `python source/thermal_analysis.py` 실행. 이 작업은 Linux Python 환경에서 실행 검증했으며 Windows 3.15.2에서는 시험하지 않았다. Python 3.12/3.13 등 호환 환경에서 `python -m pip install -r requirements.txt` 권장. CAD 체적은 이미 저장되어 있어 CadQuery는 필수 아님. 선택적으로 `python source/extract_cad_volumes.py <기존 RevD CAD ZIP 경로>` 실행 시 CadQuery 필요.

## 모델 구분과 한계
1. CAD 체적 기반 이론 열용량 및 무손실 최소 가열 시간. Rev B2 블록은 외접 부피 기준으로 비교(순체적 미확보).
2. 3D 정상상태 FVM: 상·하부 블록 개별 해석, CAD 치수 및 홀 위치를 직교 격자로 근사. 히터 구멍 벽에 균일 총열량을 가정, 목표 평균온도를 만족하는 역산 출력. 홀 내 카트리지 자체의 발열/접촉저항/온도, 실제 툴·척·다이·기판·냉각수 CFD는 미해석. 외부는 25°C, 자연대류 h=10 W/m²K, 방사율 0.30, 방사 선형화; 세라믹 경로 및 접촉 등가 열전달 0.30 W/K. 독립 블록 경계로 상대 블록의 목표 온도를 사용하므로 양 블록을 동시에 풀어 계면 에너지 보존을 강제한 모델은 아니다. 블록별 수지 검증만 수행. 작은 홀과 모서리는 격자화에 민감. 작업면은 블록의 셀 중심이며 실제 접합 계면 온도가 아님.
3. 기존 HMI 3-node 동적 모델: source/hmi_model.js 원본. 200 W 상/하, C=55/180/80 J/K 등 가정. FVM은 기존 모델에 자동 보정하지 않았고 열용량만 바꾼 별도 민감도도 제공. 모델별 결과가 다른 것은 예상됨.
4. 하부 E109는 기존 HMI 가정에서 발생. 100°C를 장시간 유지하는 데 모델상 능동 냉각 필요하나 짧은 dwell 및 다른 열용량에서는 완료 가능. 실제 실패를 단정하지 않는다.
5. 물성은 상온 대표값 고정. 강도, 산화, 열팽창, 실제 접합 품질 및 안전 검증은 별도. 400°C는 상부 설정 목표이지 최대 국부온도 또는 보증 성능 아님.

## 물성 참고자료
- Copper Development Association, C11000 Alloy: https://alloys.copper.org/alloy/C11000
- ASM/MatWeb, Aluminum 6061-T6: https://asm.matweb.com/search/SpecificMaterial.asp?bassnum=MA6061T6
- Goodfellow, MACOR: https://www.goodfellow.com/uk/brands/macor
- Watlow, FIREROD cartridge heaters: https://www.watlow.com/firerod/ (일반 제품군 참고, 특정 직경/온도에서 허용되는 출력 보증이 아님)
