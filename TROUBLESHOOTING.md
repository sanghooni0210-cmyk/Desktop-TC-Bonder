# Troubleshooting log

기존 설계·시뮬레이션 작업을 사후 정리한 기록이다. Closed는 해당 범위의 설계/모델 구현이 끝났다는 의미이며 실물 검증을 뜻하지 않는다. 각 항목은 GitHub Issues로 별도 등록할 수 있다.

## 01. 동축 Z축으로 편심 모멘트 개선

V1의 스크루 오프셋 52 mm로 50 N에서 2.60 N·m. Rev. D 동축 구조 적용. 동일 Rev. D 프레임의 편심 대조 FEA에서 최대 변위 1.022 → 0.270 μm. V1 전체 FEA 비교가 아님.

**상태:** Closed — 설계 개선 및 대조 해석 완료

**근거:** [engineering/RevD_Mechanical/TC_Bonder_RevD_Mechanical_Report.pdf](engineering/RevD_Mechanical/TC_Bonder_RevD_Mechanical_Report.pdf)

## 02. 저열용량 상부 히터 설계

외접 체적 50,000 → 10,800 mm³ (−78.4%). 동일 Cu 물성에서 열용량 감소. 200 W Rev. D의 블록 순체적 기준 무손실 최소 가열시간 64 s. 실제 승온 시간 아님.

**상태:** Closed — 예비 설계 및 해석 완료

**근거:** [engineering/RevD_Thermal/TC_Bonder_RevD_Thermal_Report.pdf](engineering/RevD_Thermal/TC_Bonder_RevD_Thermal_Report.pdf)

## 03. 힘 제어 오버슈트 개선

수치 모델 50 N 레시피에서 이전 PID/ramp는 52.897 N, E106; 조정 후 50.675 N, COMPLETE. 물리 장비 시험 아님.

**상태:** Closed — 모델 개선

**근거:** [hardware/Version_2_RevE/HMI/source/test_tuning.js](hardware/Version_2_RevE/HMI/source/test_tuning.js)

## 04. E109 접촉 후 온도 안정화 실패

300/100 °C 조건에서 하부 요구 출력 −18.75 W. 히터만으로 정상상태 유지 불가. 125 °C 대안은 모델에서 완료. 열용량 가정에 따라 단시간 완료 가능성이 달라짐. 능동 냉각 추가 미실시.

**상태:** Open — 원인 분석 완료, 물리적 개선/검증 남음

**근거:** [engineering/RevD_Thermal/TC_Bonder_RevD_Thermal_Report.pdf](engineering/RevD_Thermal/TC_Bonder_RevD_Thermal_Report.pdf)

## 05. 가이드 끝단 여유 및 정렬 정밀도

가이드 끝단 여유 1 mm; 측하중 1 N에서 가이드 변위 약 0.965 μm(외팔보 가정). 초기 오차 예산 1.448 μm, 개선 목표 0.993 μm(조건부). 상세 재설계 및 실측 없음.

**상태:** Open — 추가 검증 필요

**근거:** [engineering/RevD_Mechanical/TC_Bonder_RevD_Mechanical_Report.pdf](engineering/RevD_Mechanical/TC_Bonder_RevD_Mechanical_Report.pdf)

## 06. 품질 비교 및 Process Window

가상 접합 단면과 온도·하중·시간 조합 탐색 구현. 접합 노출 지수는 교육용 모델. 실제 품질 또는 수율 검증 아님.

**상태:** Closed — HMI 기능 구현

**근거:** [hardware/Version_2_RevE/HMI/TC_Bonder_RevE_HMI.html](hardware/Version_2_RevE/HMI/TC_Bonder_RevE_HMI.html)

## 07. 자동 로딩 모듈 통합

사전 장착 방식에서 XYZ 이송 개념으로 변경. 20개 솔리드 추가, 전체 106개. 로딩 애니메이션 및 작업 포즈 추가.

**상태:** Closed — 개념 CAD/HMI 구현

**근거:** [hardware/Version_2_RevE/documentation/Loader_BOM.csv](hardware/Version_2_RevE/documentation/Loader_BOM.csv)

## 08. 자동 로더 상세 안전 및 물리 검증

신규 로더의 간섭, 구동 정밀도, 인터록, 실제 이송 시간, 도어 개폐 및 그리퍼 상세 설계 미검증.

**상태:** Open — 현재 과제 범위 밖

**근거:** [hardware/Version_2_RevE/documentation/geometry_check.json](hardware/Version_2_RevE/documentation/geometry_check.json)

## 09. XYθ 상면 정렬 시각화

기존 시연 영상에 위치 및 회전 보정 상면 모식도를 삽입. 실제 미세 이동은 확대 시각화. Rev. E CAD 전체 재렌더링 아님.

**상태:** Closed — 영상 수정

**근거:** [simulation/RevD_Game_Demo_v2_Alignment/Version_Comparison_Basis.txt](simulation/RevD_Game_Demo_v2_Alignment/Version_Comparison_Basis.txt)
