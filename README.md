# Desktop TC Bonder | 교육용 열압착 접합 장비

**Version 2 · Rev. E** — UNIST 첨단 반도체 패키징 기술 PBL / 교육용 가상 프로토타입

![Version 2 assembly](hardware/Version_2_RevE/images/02_internal_assembly.png)

## 프로젝트 개요
HBM 등 첨단 패키징의 열압착 접합 원리, 정밀 위치 보정, 온도·하중 제어와 공정 조건에 따른 가상 품질 변화를 실습하는 데스크톱 장비를 설계했다. 자동 로딩 모듈, 동축 Z 구동부, 상·하부 독립 가열, 듀얼 비전 및 XYθ 스테이지를 통합한다. 본 프로젝트는 AI 보조 설계 및 수치 시뮬레이션 결과이며, 실물 장비 제작이나 실측 검증을 수행한 것은 아니다.

## 빠른 시작
- [HMI HTML 원본](hardware/Version_2_RevE/HMI/TC_Bonder_RevE_HMI.html): 다운로드 후 Chrome/Edge에서 실행. 또는 저장소의 GitHub Pages가 활성화되면 배포 링크로 실행.
- [최종 CAD STEP](hardware/Version_2_RevE/cad/TC_Bonder_RevE_full.step): STEP 지원 CAD에서 열기.
- [최종 A3 컬러 도면 (15p)](hardware/Version_2_RevE/drawings/TC_Bonder_V2_RevE_Drawing_Pack_A3_Final.pdf)
- [전체 BOM](hardware/Version_2_RevE/documentation/BOM.csv) / [로더 BOM](hardware/Version_2_RevE/documentation/Loader_BOM.csv)
- [최종 통합 공정 시연 영상 MP4 / Final demonstration](simulation/final/TC_Bonder_V2_Final_Demo.mp4) — 다운로드 후 재생 (3분 43초, 한국어 자막·무음). 장비 구조, 자동 로딩, 열압착 공정, XYθ 상면 정렬, 온도·하중 트렌드 및 HMI 사용·품질 분석을 한 영상에 통합하였다. 기존 시각화 자료를 바탕으로 편집한 교육용 시연이며, Rev. E CAD 전체를 새로 렌더링하거나 실제 장비 성능을 검증한 영상은 아니다. 저장소용 영상은 해상도와 재생 시간을 유지하여 재인코딩하였다.

## 버전 정의 및 설계 비교
| 항목 | Version 1 (Rev. C) | 중간 Rev. D | Version 2 (Rev. E) |
|---|---:|---:|---:|
| 외접 치수 (mm) | 560 × 540 × 578 | 500 × 450 × 550 | 500 × 600 × 550 |
| 주차 상태 면적 (mm²) | 302400 | 225000 | 300000 |
| 모델링 부품 수 | 88 | 86 | 106 |
| 상부 Cu 블록 (mm) | 50 × 50 × 20 | 30 × 30 × 12 | 30 × 30 × 12 |
| 하중 전달 | 52 mm 편심 스크루 | 동축 | 동축 |
| 시편 공급 | 사전 장착 | 사전 장착 | XYZ 자동 로딩 개념 |

V2 전체는 8개 모듈, 83종, 106개 모델 솔리드이며, 로더는 19종 20개 솔리드다. 주차 외접 치수에는 도어 개방·정비 공간이 포함되지 않는다. Rev. B2는 별도 선행 중간고사 설계이다.

## 제어 및 공정
기판 픽업·안착 → 다이 픽업·인계 → 로더 후퇴 → 안전 확인 → 진공 고정 → 독립 예열 → 비전 진입·XYθ 보정 → 비전 후퇴 → Z축 하강 → 힘 제어 → 접합 유지 → 하중 유지 냉각 → 해제·복귀.

HMI는 레시피 설정, 3D 뷰, 온도/하중/정렬 트렌드, 본딩 안전 인터록, 가상 품질 비교, 접합 단면 모식도, 공정 조건 탐색 및 CSV/JSON 저장을 지원한다. 로딩은 개념 애니메이션으로 본딩 시간에 포함되지 않는다. 제어 모델은 PID 및 집중열용량 근사를 사용한다.

| 기준 레시피 | 모델 결과 |
|---|---|
| 상부 300 °C / 하부 150 °C / 30 N / 5 s | 본딩 공정 349.1 s (로딩 제외) |
| 초기 X +25 μm, Y −15 μm, θ 0.08° | 정렬 직후 edge error 0.111 μm; 접합 중 약 0.103 μm |
| 최대 온도 및 하중 | 상부 300.71 °C / 하부 150.83 °C / 30.40 N |

## 공학 검증 자료 (Rev. D 핵심 장비)
- [열전달 보고서](engineering/RevD_Thermal/TC_Bonder_RevD_Thermal_Report.pdf): 블록 3D FVM, 열수지, MACOR 단열 및 온도 제어 가능 영역.
- [구조·구동 보고서](engineering/RevD_Mechanical/TC_Bonder_RevD_Mechanical_Report.pdf): HEX8 FEA, 모달, 열변형 민감도, 추력 및 광학 오차 예산.
- [V2 CAD 검증](hardware/Version_2_RevE/documentation/geometry_check.json) / [HMI 브라우저 검증](hardware/Version_2_RevE/HMI/browser_test_results.json)
- [트러블슈팅 기록](TROUBLESHOOTING.md) / [설계 변경 이력](CHANGELOG.md)

## 폴더 구조
- `hardware/`: V1, 중간 Rev. D, V2 CAD·도면·BOM·생성 코드; V2의 HMI 폴더 포함
- `engineering/`: Rev. D 열/구조/정밀도 보고서, 원 데이터, 실행 코드
- `software/`: 중간 Rev. D HMI 비교 기준
- `simulation/`: 공정 시연, 원본 데이터 및 편집 코드
- `docs/`: GitHub Pages 배포용 독립 HTML

## 재현 및 제한사항
완성 STEP 및 HMI는 생성 환경 없이 열 수 있다. Python CAD/해석 코드의 CadQuery, NumPy, SciPy, VTK 등 의존성과 원래 작업 경로는 개별 README를 참고하며, 영상 및 일부 해석 스크립트는 기존 환경의 절대 경로·외부 자료를 사용하므로 경로 수정과 별도 설치가 필요하다. Windows 환경에서 모든 재생성 코드를 다시 검증한 것은 아니다. HMI HTML은 `hardware/Version_2_RevE/HMI/source/build_html.py`로 재생성할 수 있고 배포용 `docs/index.html`도 함께 갱신해야 한다.

Rev. D 열/구조 해석은 Rev. E 로더 전체 연성 해석이 아니며, 편심 비교는 동일 Rev. D 프레임에 가한 대조 하중이다. ±1 μm는 설계 목표이고 실제 반복 정밀도 측정 결과가 아니다. 로더 간섭·정밀도·새 인터록·실제 시간과 도어 개폐 메커니즘은 미검증이다. 품질 지수·단면 그림은 교육용 가정이지 실제 접합 품질·수율 예측이 아니다. 제작 승인용이 아니다.

GitHub 등록은 이미 수행한 설계 과정을 사후 정리한 것으로, 커밋 및 Issue 생성 시각은 등록 시각이며 실제 개발일을 소급 재현하지 않는다. 강의자료 및 중간고사 원본은 포함하지 않았다.
