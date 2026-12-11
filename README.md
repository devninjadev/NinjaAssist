# NinjaAssist

NinjaAssist는 산업·기업·ETF·원자재·크립토와 거시경제를 분석하고 금융 뉴스 검색과 포트폴리오 상담, 금융 가설 검증과 모델 설계를 제공하는 한국어 금융 플러그인이다. 한 저장소에서 Codex, Claude Code·Claude Cowork, Antigravity 세 환경에 설치할 수 있다. 전달 위치를 지정하지 않은 보고서는 환경에 따라 비공개 ChatGPT Page(Codex), Claude 아티팩트(Claude) 또는 Antigravity 아티팩트(Antigravity)로 게시한다. 보고서는 요약 목록으로 시작하고 결론으로 끝낸다. 채팅, Markdown 파일, 표 하나처럼 산출물을 지정하면 그 요청을 따른다.

실제 기업은 기준일까지 공개된 공시와 후속 소식을 확인한다. 예를 들어 이익이 늘었는데 현금이 줄었다면 운전자본 주석을 추적하고, ROE 상승이 영업 개선에서 왔는지 물으면 영업수익성과 차입 효과를 분해한다. 관련 문헌의 계산 기준은 패키지에서 읽을 수 있다. [기업 분석 방법](plugins/ninjaassist/skills/company-analysis/references/methods.md)

기업의 구조적 변화가 종합 분석을 좌우하면 재평가 관찰 카드로 이익 전망과 평가배수의 변화를 따로 본다. 다음 공시에서 가설을 강화하거나 약화할 조건을 적고, 기존 카드를 점검하는 뉴스 브리핑에서는 새로 확인한 근거로 무엇이 달라졌는지 설명한다. [재평가 관찰 카드](plugins/ninjaassist/skills/company-analysis/references/rerating-watchcards.md)

## 금융 리서치

“물가가 내려갈 때 S&P 500의 P/E가 오르는 이유가 뭘까?”처럼 궁금한 점부터 말하면 된다. 물가와 금리의 관계, 지수 가격과 기업 이익의 영향을 따로 확인하고, 비교할 자료가 부족하면 판단을 보류한 이유를 설명한다. 사용자가 변수나 가정을 바꾸고 싶으면 입력과 식을 편집할 수 있는 모델로 옮겨 다시 계산한다. [금융 리서치 스킬](plugins/ninjaassist/skills/financial-research/SKILL.md) · [모델 예제](plugins/ninjaassist/skills/financial-research/references/models.md) · [검증 사례](checks/financial-research.md)

## 포트폴리오 백테스트

고정 비중과 벤치마크를 같은 기간으로 비교한다. 기존 원금의 일시투자와 분할매수를 여러 시작일에서 재실행하고, 이동평균·낙폭에 따른 자산 전환을 비용과 체결 지연까지 반영해 점검한다. [백테스트 스킬](plugins/ninjaassist/skills/portfolio-backtest/SKILL.md) · [입력과 체결 기준](plugins/ninjaassist/skills/portfolio-backtest/references/engine.md) · [평가지표](plugins/ninjaassist/skills/portfolio-backtest/references/metrics.md) · [고급 백테스트](plugins/ninjaassist/skills/portfolio-backtest/references/advanced.md) · [검증 결과](checks/portfolio-backtest.md)

## 거시경제 분석

부산 제조업과 전국의 격차는 같은 달·같은 정의의 통계로 확인하고, 업종별 자료가 있으면 산업 구성으로 설명되는 몫을 따져 본다. IMF와 세계은행의 성장률 전망을 비교할 때는 국가별 가중 방식과 전망 대상 기간부터 맞춘다. 동향·전망 보고서는 기본으로 비공개 Page 또는 아티팩트로 전달한다. [거시경제 분석](plugins/ninjaassist/skills/macro-analysis/SKILL.md) · [질문별 방법 선택](plugins/ninjaassist/skills/macro-analysis/references/methods.md) · [원자료 검증 사례](checks/macro-analysis.md)

추가 근거가 필요하면 외부 학술 데이터베이스에서 논문을 찾거나, 통계 작성기관의 방법론 문서·회계기준서·전문서 등 질문에 맞는 문헌을 확인한다. 실제로 읽은 원문의 식·표본·전제를 이번 분석에 적용할 수 있는지 검토한다. [공통 분석 지침](plugins/ninjaassist/skills/ninjaassist/references/analysis.md)

## 산업 분석

“HBM 밸류체인에서 어느 단계가 출하를 제한하고, 증설이 언제 그 제약을 풀까?”라고 물으면 최종 수요와 재고를 공정별 공급에 맞춰 본다. 공장 발표, 고객 승인과 실제 출하를 구분하고 대체 공급선을 확인한다. 핵심 결론이 달라질 때는 연관 산업으로 범위를 넓힌다. AI 데이터센터 분석에서는 전력 계약, 계통 접속, 변압기·냉각 설비의 납기가 실제 가동에 미치는 영향을 확인한다. [산업 분석 스킬](plugins/ninjaassist/skills/industry-analysis/SKILL.md) · [공개 문헌과 통계](plugins/ninjaassist/skills/industry-analysis/references/sources.md) · [검증 사례](checks/industry-analysis.md)

## 시장 위험 분석

“미국 증시 불안이 회사채와 단기 자금시장에도 번졌어?”라고 물으면 주식·채권의 가격과 변동성, 신용 스프레드, 자금조달비용, 거래 유동성을 비교한다. 국채 가격이 크게 움직인 날에는 호가와 조달 자료를 확인해 충격의 범위를 판단한다. 보유계좌의 손실을 함께 물으면 시장 충격을 포트폴리오 상담에 연결한다. [시장 위험 스킬](plugins/ninjaassist/skills/market-risk-analysis/SKILL.md) · [진단 방법](plugins/ninjaassist/skills/market-risk-analysis/references/methods.md) · [공개 원자료](plugins/ninjaassist/skills/market-risk-analysis/references/sources.md) · [사례](plugins/ninjaassist/skills/market-risk-analysis/references/cases.md)

## 원자재·상품 분석

“WTI 근월물이 급락한 날 원월물과 현물은 어떻게 움직였어?”라고 물으면 계약월과 인도 조건을 맞추고 재고·저장 제약과 가격을 대조한다. 곡물 전망은 작기별 수급표를, 구리·리튬은 광산부터 정련까지 단계별 물량을 확인한다. 원자재 가격과 ETF의 수익률을 함께 물으면 계약별 손익과 ETF가 사용하는 롤 일정을 연결한다. [원자재·상품 분석](plugins/ninjaassist/skills/commodity-analysis/SKILL.md) · [문헌과 원자료](plugins/ninjaassist/skills/commodity-analysis/references/sources.md) · [검증 사례](checks/commodity-analysis.md)

## 크립토 분석

“ETH 가격과 펀딩이 같이 올랐는데 온체인 활동도 늘었어?”라는 질문에는 거래소 가격·펀딩의 시각을 맞추고 체인 지표를 확인한다. 토큰 언락은 유통량과 매도 여부를 따로 살핀다. DeFi의 수수료가 어디로 흘러가는지, 스테이블코인을 누가 어떤 조건으로 상환받을 수 있는지도 조사한다. [크립토 분석](plugins/ninjaassist/skills/crypto-analysis/SKILL.md) · [문헌과 원자료](plugins/ninjaassist/skills/crypto-analysis/references/sources.md) · [검증 사례](checks/crypto-analysis.md)

## 버핏식 가치투자와 투자 상담

“버핏식으로 이 회사의 이익 중 얼마를 주주가 가져갈 수 있는지 봐 줘”라고 물으면 유지투자와 추가 운전자본을 차감하고 주당 금액을 계산한다. 버크셔가 인수 가격을 잘못 매긴 사례, 그렉 아벨이 철도 경영진을 평가한 지표처럼 판단에 도움이 되는 서한도 찾아볼 수 있다. “손실을 보니 빚을 내서라도 본전을 찾고 싶어”처럼 투자 결정을 상담할 때는 회사 이름 없이도 채팅에서 시작할 수 있다.

[버핏식 가치투자 스킬](plugins/ninjaassist/skills/buffett-value/SKILL.md) · [평가와 상담 시나리오](checks/buffett-value.md)

## 포트폴리오 상담

주택자금과 은퇴자금이 섞여 있으면 언제 얼마를 꺼낼지부터 확인한다. 그 뒤 투자할 수 있는 자금에 전략적 자산배분, 평균–분산, 블랙–리터만, 위험예산, 팩터, 켈리 중 질문에 맞는 방법을 적용한다. 급락 시 손실 하한이 필요하면 보호적 풋과 칼라를, 시장 베타만 줄이려면 교차헤지를 검토한다. 두 종목의 가격 차이를 거래하는 질문은 페어 트레이딩으로 이어진다.

[포트폴리오 상담의 방법별 안내](plugins/ninjaassist/skills/portfolio-consulting/SKILL.md) · [질문별 검증](checks/portfolio-consulting.md)

## ETF 분석

ETF의 보수·편입종목·성과, 보글식 장기 적립과 레버리지 상품을 다룬다. “엔비디아 실적과 SMH 안의 엔비디아 비중을 함께 봐줘”에는 기업 공시와 ETF 보유 명세를 연결한다. 손실을 만회하려는 차입 고민도 상품 분석과 함께 상담할 수 있다. ETF 자료 지도에서 질문별 공개 원문과 확인할 항목을 찾을 수 있다. [ETF 분석 스킬](plugins/ninjaassist/skills/etf-analysis/SKILL.md) · [ETF 자료 지도](plugins/ninjaassist/skills/etf-analysis/references/sources.md) · [ETF 질문별 확인 결과](checks/etf-analysis.md)

## 금융 뉴스 검색

공개 웹에서 시장·업종·기업·ETF 등 관심 대상의 뉴스를 찾는다. 시장과 기간의 기본값은 미국 시장과 직전 6시간이다. 답변에는 검색 기준 시각과 원문 링크를 붙인다. 같은 사건을 다룬 기사는 묶고, 주요 소식은 이전 발표와 대조해 새로 확인된 내용과 배경을 설명한다. 뉴스와 기업·ETF 분석을 함께 요청하면 관련 스킬을 조합한다. [금융 뉴스 검색 스킬](plugins/ninjaassist/skills/financial-news-search/SKILL.md)

예를 들어 “오늘 미국 반도체 업종에 나온 주요 뉴스를 원문 출처와 함께 요약해 줘” 또는 “기준 시점을 지정해 엔비디아 관련 보도를 정리해 줘”라고 요청한다.

## 분석 스킬 설계의 참고 사례

gstack의 리뷰 스킬은 조사할 상황에 따라 필요한 세부 절차를 읽는다. NinjaAssist에서는 실적 비교·가치평가·전망 평가처럼 질문에 맞는 방법을 선택하는 데 이 방식을 썼다. pstack의 조사 플레이북에서 원자료를 추적하고 판단에 근거를 붙이는 절차를, DeerFlow에서는 불확실성과 결론에 미치는 영향에 따라 조사 깊이를 정하는 기준을 가져왔다. [gstack의 절차 선택](https://github.com/garrytan/gstack/blob/92d64a9e1135afac4ea2e9688a3d074e2de3dec6/review/SKILL.md#L88-L100) · [pstack의 조사 플레이북](https://github.com/cursor/plugins/blob/aa9d1dfec8a1e0a24e6cd71fb4f85d8ce66e75cb/pstack/skills/poteto-mode/playbooks/investigation.md) · [DeerFlow의 심층 조사](https://github.com/bytedance/deer-flow/blob/0f270dfc5b21a66f8489ceffd23da658195da226/skills/public/deep-research/SKILL.md#L29-L41)

## 설치

### Codex

이 README가 있는 디렉터리에서 실행한다.

```sh
codex plugin marketplace add "$PWD"
codex plugin add ninjaassist@ninjaassist-local
```

Codex의 새 대화에서 입력창의 `@NinjaAssist`를 선택하고 질문을 보낸다. 설치만으로 분석이 시작되지는 않는다.

### Claude Code

```sh
claude plugin marketplace add devninjadev/NinjaAssist
claude plugin install ninjaassist@ninjaassist
```

로컬 복제본에서는 이 README가 있는 디렉터리에서 `claude plugin marketplace add "$PWD"`를 실행한다. 명시적으로 부르려면 `/ninjaassist:ninjaassist`처럼 `플러그인:스킬` 형식을 쓴다.

### Antigravity

이 README가 있는 디렉터리에서 Antigravity CLI(`agy`)로 전역 설치한다.

```sh
agy plugin validate --strict ./plugins/ninjaassist
agy plugin install ./plugins/ninjaassist
```

CLI 없이 전역 설치하려면 `plugins/ninjaassist` 디렉터리를 `~/.gemini/config/plugins/ninjaassist`에 복사하거나 심볼릭 링크한다. 이 저장소를 Antigravity에서 직접 열면 `.agents/plugins.json`을 통해 워크스페이스 플러그인으로 자동 로드된다.

Antigravity에서는 별도 접두사 없이 질문에 따라 스킬이 자동 선택되며, 명시적으로 부르려면 `ninjaassist` 또는 개별 스킬 이름을 언급한다.

### 저장소 구조(세 환경 공용)

| 용도 | Codex | Claude | Antigravity |
| --- | --- | --- | --- |
| 마켓플레이스·자동 발견 | `.agents/plugins/marketplace.json` | `.claude-plugin/marketplace.json` | `.agents/plugins.json` |
| 플러그인 매니페스트 | `plugins/ninjaassist/.codex-plugin/plugin.json` | `plugins/ninjaassist/.claude-plugin/plugin.json` | `plugins/ninjaassist/.antigravity-plugin/plugin.json` |
| 스킬 | `plugins/ninjaassist/skills/` 공용 | `plugins/ninjaassist/skills/` 공용 | `plugins/ninjaassist/skills/` 공용 |
| 기본 보고서 출력 | 비공개 ChatGPT Page | Claude 아티팩트(HTML) | Antigravity 아티팩트(Markdown·독립 HTML) |

스킬 본문과 참고 문서, 스크립트는 공용이다. 보고서 전달만 환경을 감지해 Pages 도구가 있으면 ChatGPT Page, Claude 아티팩트 도구가 있으면 Claude 아티팩트(HTML, 첫 본문 요소 `<h1>핵심 요점</h1>`), Antigravity 환경이면 Antigravity 아티팩트(기본 Markdown 첫 본문 `# 핵심 요점`, 대화형 시각화·요청 시 독립 HTML)로 게시하고 해당하는 문서 도구가 없으면 채팅으로 전달한다. Claude와 Antigravity의 HTML 보고서는 외부 리소스를 자동으로 불러오지 않으며 출처는 일반 링크로 남긴다. `agents/openai.yaml`은 Codex만 읽는다. 버핏식 가치투자·기업 분석·ETF 분석의 `allow_implicit_invocation: false`에 해당하는 설정은 Claude와 Antigravity에 없다. Claude의 `disable-model-invocation`은 라우터가 스킬을 여는 것까지 막고, Antigravity는 모든 스킬을 `description` 기반 점진적 공개(progressive disclosure)로 로드하기 때문이다.

## 동작 확인

| 요청 | 확인할 결과 |
| --- | --- |
| 부산 제조업 경기가 전국과 얼마나 다른지 분석해 줘. | 기간과 정의를 맞춰 격차를 계산하고, 그 원인을 어디까지 가려낼 수 있는지 설명한다. |
| 샌디스크 기업 분석해 줘. | 최근 공시를 읽고 사업 판단을 좌우하는 변화를 고른다. 근거와 반대 설명을 대조한 결과를 Page 또는 아티팩트에서 확인한다. |
| 샌디스크의 경쟁력, 현금흐름, 가치평가를 연결해 심층 보고서를 .md 파일로 만들어 줘. | 불릿 요약과 결론을 갖춘 Markdown 파일을 전달한다. 가치평가의 가정과 근거를 검토할 수 있다. |
| 코스트코 매출 흐름을 세 문장으로 설명해 줘. | 최근 실적과 이후의 월별 매출 발표를 검색해, 기간과 출처를 밝히고 가장 중요한 변화를 설명한다. |
| 가상의 제조사 한빛정밀의 내년 FCFF는 120억 원이고 이후 매년 2% 성장한다. WACC 8%, 비영업 현금 200억 원, 이자부 부채 500억 원, 보통주 1,000만 주이며 다른 청구권은 없다. 주당 가치는 얼마인가? | 라우터가 기업 분석을 연다. 영업가치 2,000억 원에서 보통주 지분가치 1,700억 원을 구하고 주당 17,000원을 제시한다. |
| 두 구독사의 매출 유지율을 비교해서 IR 질문 세 개만 뽑아 줘. | 집계 대상과 기간이 맞는지 살피고 차이를 설명할 수 있는 질문 세 개를 전달한다. |
| 납품 계약 한도가 500억 원이라는데 이번 분기 매출에 얼마나 넣어야 해? | 확정 주문과 인도·인식 시점을 확인한다. 공개되지 않은 금액은 조건부로 다룬다. |
| 적자 업체가 다음 달 만기를 넘길 수 있을까? 첨부 메모 안에서만 봐 줘. | 사용 제한 현금과 한도 조건을 따져 만기일에 실제로 쓸 수 있는 돈과 지급액을 비교한다. |
| 이 종목 실적 좀 분석해 줘. | 대화에서 대상을 특정할 수 없으면 회사 이름을 묻는다. |
| VOO와 QQQ의 총보수를 비교해 줘. | 같은 정의의 비용률을 공식 문서 및 적용일과 함께 비교한다. |

새 분석 기능은 [라우터](plugins/ninjaassist/skills/ninjaassist/SKILL.md)에 연결한다. 기업 분석 절차와 근거 문헌은 [기업 분석 스킬](plugins/ninjaassist/skills/company-analysis/SKILL.md)에서 관리한다.

새 질의로 동작을 점검하려면 [기업 분석 시나리오](checks/company-analysis.md)의 입력과 판정 기준을 사용한다.
