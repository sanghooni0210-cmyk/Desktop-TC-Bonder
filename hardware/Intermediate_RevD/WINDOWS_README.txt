Rev D - Windows 실행 및 재검증

1. Python 3.12 64-bit와 Windows Python launcher(py)를 설치합니다. 기존 Python 3.15 삭제 불필요.
2. ZIP 전체를 압축 해제합니다. 가능하면 로컬의 짧은 경로(예: C:\TC_Bonder_RevD)에 저장합니다.
3. 01_setup_windows.bat 실행: .venv 생성 및 필요한 패키지 설치. 인터넷 연결 필요.
4. 02_verify_windows.bat 실행: CAD 형상, STEP 재가져오기, 24개 이산 자세 및 DXF 파일 검사와 개선 전후 재현 검사. documentation/verification_replay.json 생성. 원본 CAD 및 도면은 변경하지 않음.
5. 03_rebuild_windows.bat (선택): 기존 CAD/도면/렌더링을 덮어써서 재생성. 먼저 백업 권장. VTK 렌더링은 그래픽 환경에 따라 실패할 수 있음.

verification_reference.json / verification_console.txt: Linux Python 3.13.5, CadQuery 2.8.0에서 실제 실행한 참조 결과. Windows 설치 및 배치 파일은 Windows 기기에서 직접 검증하지 못했음.

개선 전 비교는 README의 이전 치수에 따라 해당 부품 형상을 재구성한 회귀 검사이며, 이전 버전 전체 원본 CAD는 아님. 24개 이산 자세(일부 중복)만 검사. 열/구조 성능 및 실제 장비 안전은 검증하지 않음.
