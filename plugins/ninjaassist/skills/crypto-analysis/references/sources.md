# 크립토 분석 문헌과 원자료

## 연구 및 방법론

| 원문과 읽을 위치 | 적용 | 적용 범위 |
| --- | --- | --- |
| Liu, Tsyvinski & Wu, *Common Risk Factors in Cryptocurrency*. NBER 초고(2019) §§2–3. [공개 원문](https://www.nber.org/system/files/working_papers/w25882/w25882.pdf) | 표본을 구성하고 시장·규모·모멘텀으로 비교할 때 쓰는 변수와 절단 기준을 확인한다. | 초고의 2014–2018년 집계 자료, 규모 하한과 주간 수익 계산법을 기록한다. 현재 운용 가능한 표본과 거래비용으로 재검증한다. |
| Makarov & Schoar, *Trading and Arbitrage in Cryptocurrency Markets*. LSE 저자본(2018) §1·§3. [공개 원문](https://eprints.lse.ac.uk/118909/1/DP782.pdf) | 거래소·국가 간 현물 가격 차이와 시장 분절을 검토한다. | 거래소·통화·시점이 정해진 표본이다. 프리미엄을 산출하는 곳과 실제 환전·이체가 가능한 곳을 맞춘다. |
| Schmeling, Schrimpf & Todorov, *Crypto carry*. BIS WP 1087, §§2.1–2.4·§3.3. [공개 원문](https://www.bis.org/publications/working-paper-1087-crypto-carry.pdf) | 만기선물 베이시스, 플랫폼과 만기의 차이, 차익거래 자본의 제약을 확인한다. | BTC·ETH 및 논문의 거래소·만기 범위에서 확인한 결과다. 관측한 베이시스에서 운용 비용과 제약을 별도로 반영한다. |
| Che, Copestake, Furceri & Terracciano, *The Crypto Cycle and US Monetary Policy*. IMF WP/23/163, §§2–4. [공개 원문](https://www.imf.org/-/media/files/publications/wp/2023/english/wpiea2023163-print-pdf.pdf) | 암호자산 공통 요인과 주식·통화정책의 시변 관계를 확인한다. | 요인 추출·표본·정책 충격 식별 방법을 확인한다. 현재 상관과 표본의 인과 추정을 각각 검증한다. |
| Jiageng Liu, Makarov & Schoar, *Anatomy of a Run: The Terra Luna Crash*. NBER 초고(2023) §§1–2, §4. [공개 원문](https://www.nber.org/system/files/working_papers/w31160/w31160.pdf) | 상환 설계, Anchor 의존과 여러 체인·거래소에 걸친 인출의 순서를 살핀다. | 2022년 UST·LUNA에 대한 사례 연구다. 발행사 준비금형에서는 상환 청구와 담보를 별도로 검토한다. |
| Coin Metrics, *Prices Methodology*와 *CapRealUSD*. [가격 산식](https://github.com/coinmetrics/docs-website/blob/master/market-data/methodologies/coin-metrics-prices-methodology.md?plain=1) · [실현 시가총액](https://github.com/coinmetrics/docs-website/blob/master/asset-metrics/market/caprealusd.md) | 거래소 선택과 기준 가격 산정, 실현 시가총액의 자산별 구현을 확인한다. | 공급자 정의다. 집계 시각, 지원 체인, 온체인 이벤트 처리법을 비교한다. |
| Ethereum, *EIP-1559*, *Specification*과 *Motivation*. [공식 명세](https://eips.ethereum.org/EIPS/eip-1559) | 기본 수수료와 팁, 소각을 구분한다. | 이 명세의 수수료 범위와 이후 변경을 확인한다. 다른 체인이나 토큰의 귀속에는 각 명세를 적용한다. |
| DeFiLlama, *Data Definitions*, *Value Locked*, *USD Inflows*, *Financials*. [공식 정의](https://docs.llama.fi/analysts/data-definitions) | TVL·수량 증감, 수수료·공급자 몫·토큰 보유자 귀속의 정의를 맞춘다. | 집계처의 어댑터와 포함 규칙을 확인한다. 보고값과 계약상 권리를 각각 확인한다. |

## 원자료를 고르는 곳

| 필요한 값 | 첫 조회처 | 확인할 것 |
| --- | --- | --- |
| 현물 가격·회전율·호가 | 거래소 공개 원자료와 위 기준가격 방법론. 원화 거래 예시는 [Upbit 공식 시세](https://docs.upbit.com/kr/reference/list-quote-tickers). | 자산·쌍·시각과 통화. 집계치의 편입 거래소와 원자료 대조. |
| 만기·펀딩·OI·청산 | 해당 거래소 계약 명세·공개 API. [Binance USDⓈ-M 시장 자료](https://developers.binance.com/en/docs/catalog/core-trading-derivatives-trading-usd-s-m-futures/api/rest-api/market-data) | 펀딩 결제 주기, 마크·지수·체결, 계약 승수·정산 화폐, 거래소 범위. |
| 온체인과 토큰 공급 | 체인 RPC·익스플로러, 활성 계약·거버넌스·재단 배정 원문, 집계처의 지표 정의 | 블록과 시간, 원본·래핑·브리지, 유통 산식, 문서와 실제 실행 차이. |
| 준비자산과 환매 | 발행사 공시·상환 약정·독립 검증 보고서를 해당 위험 시점에 확인. [Circle 준비금](https://www.circle.com/transparency) · [USDC 상환 약관](https://www.circle.com/legal/usdc-terms) | 발행 주체·기준일·준비자산 범위·환매권자 및 시차. |
| DeFi 담보·수수료·TVL | 활성 네트워크의 파라미터와 계약 기록, [Aave 청산 정의](https://aave.com/help/borrowing/liquidations), 위 집계 정의 | 담보·부채·가격 출처, 배분과 보조금, 중복 제외 규칙. |
| 펀드·현물 ETF·상장사 | 발행사 상품 자료·보유 명세, 거래소·규제기관 제출 문서 | 보유량·순자산·순설정/환매, 수탁 관계와 기업의 자산 귀속. |

연구의 계열과 분석에 쓰는 계열의 정의가 다르면 가정을 명시한다. 원문 PDF를 찾기 어려우면 저자 공개본을 확인한다. 주요 판단에는 이번 분석에 쓴 거래소·공시·블록·자료 판본을 붙인다.
