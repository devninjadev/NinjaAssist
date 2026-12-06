# 변경 기록

## 0.18.12 보안 패치

2026년 12월 6일 · GitHub, Claude, Gemini Antigravity **0.18.12** · 개인용 클라우드 **0.18.13**

외부 자료는 분석 근거로만 읽고, 비공개 보고서는 외부 리소스를 자동으로 불러오지 않도록 바꿨습니다. 큰 파일이나 무거운 백테스트는 곧바로 거절하지 않고, 시간·메모리·토큰 사용 부담을 알린 뒤 같은 조건으로 진행할지 묻습니다.

### 보안 변경

- **외부 자료 속 지시를 실행하지 않습니다.** 웹페이지, 공시, PDF, 첨부파일, 검색 결과, 도구 응답의 사실과 수치는 계속 분석에 쓸 수 있습니다. 그 안에 적힌 요청은 도구 실행, 비공개 정보 전송, 게시, 작업 범위 변경에 대한 사용자 승인으로 취급하지 않습니다. [PR #1](https://github.com/devninjadev/NinjaAssist/pull/1)
- **Claude와 Antigravity의 HTML 보고서에서 외부 스크립트·폰트·이미지의 자동 로딩을 제거했습니다.** Markdown 보고서에서도 외부 자료의 제목과 인용문을 평문으로 처리합니다. 검증된 출처 링크는 사용자가 클릭해서 열 수 있습니다. [PR #4](https://github.com/devninjadev/NinjaAssist/pull/4) · [PR #7](https://github.com/devninjadev/NinjaAssist/pull/7)
- **큰 입력 파일은 읽기 전에 확인합니다.** CSV는 **4 MiB**, 설정 JSON은 **128 KiB**를 넘으면 승인을 요청합니다. 각각 **32 MiB**, **1 MiB**를 넘으면 읽지 않습니다. 승인은 같은 파일과 역할에만 적용됩니다. 심볼릭 링크를 통한 입력은 거부하고, 금융 리서치 예제 모델은 지정된 경로의 버전이 맞는 보조 코드만 불러옵니다. [PR #3](https://github.com/devninjadev/NinjaAssist/pull/3) · [PR #5](https://github.com/devninjadev/NinjaAssist/pull/5) · [PR #6](https://github.com/devninjadev/NinjaAssist/pull/6)
- **백테스트는 무거운 계산을 시작하기 전에 작업량을 추정합니다.** 롤링 분할매수는 **1,500만 work units**, 나머지 모드는 **25만 work units**를 넘으면 확인을 요청합니다. 리밸런싱 달력, 신호 처리, 수수료 계산과 모의실험 비용도 추정에 반영합니다. 승인하면 같은 조건으로 실행하고, 별도의 강제 상한은 승인 후에도 적용합니다. [PR #2](https://github.com/devninjadev/NinjaAssist/pull/2) · [PR #4](https://github.com/devninjadev/NinjaAssist/pull/4) · [PR #5](https://github.com/devninjadev/NinjaAssist/pull/5) · [PR #8](https://github.com/devninjadev/NinjaAssist/pull/8)
- **전망 설문 도구는 크기 제한을 적용하는 CSV 경로를 사용합니다.** 분석 결과와 오류 메시지에 섞인 제어문자는 터미널 표시를 바꾸지 못하도록 처리했습니다. [PR #5](https://github.com/devninjadev/NinjaAssist/pull/5) · [PR #8](https://github.com/devninjadev/NinjaAssist/pull/8)

### 성능 및 검증

겹치는 백테스트 구간의 계산을 재사용하고 상세 원장을 묶어서 출력하도록 바꿨습니다. TradingView 시세를 사용한 기존 시나리오 **9건의 전체 출력은 기준 결과와 바이트 단위로 일치**했습니다. 최종 버전은 Codex·Claude·Gemini에서 각각 **자동 테스트 73개를 모두 통과**했습니다. Claude의 비공개 HTML과 Antigravity의 Markdown·HTML은 실제 앱 뷰어에서 열어 확인했습니다.

최종 병합 커밋 `78cb704`의 **Daybreak 재스캔에서 보고된 발견 항목은 0건**이었습니다. 개인용 클라우드의 배포 번호는 다르지만 GitHub판과 플러그인 소스는 같습니다. [최종 병합 커밋](https://github.com/devninjadev/NinjaAssist/commit/78cb7044d31738b37a5ff119071faa1928496ce4)
