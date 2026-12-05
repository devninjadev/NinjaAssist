# 시장 위험 공개 원자료

분석 대상과 같은 시장의 자료를 우선한다. 지표를 조회할 때 생성기관·시리즈명, 관측일·발표일, 단위·만기·집계 범위를 확인한다. 호가나 라이선스 자료가 공개되지 않으면 대체 자료의 종류를 표시하고 결론의 범위를 줄인다.

## 미국 및 글로벌

| 질문 | 공개 출발점 | 확인할 항목 |
| --- | --- | --- |
| 주식 불안이 넓게 퍼졌나? | [Cboe VIX 및 과거 자료](https://www.cboe.com/tradable-products/vix/vix-historical-data/) · [FRED S&P 500](https://fred.stlouisfed.org/series/SP500) · [S&P 500 Equal Weight](https://www.spglobal.com/spdji/en/indices/equity/sp-500-equal-weight-index/) | VIX, 필요하면 [선물 기간구조 읽는 법](../../ninjaassist/references/market-sentiment.md#수준과-방향-읽기). 지수와 동일가중 지수를 같은 수익률 버전·기간으로 비교한다. 동일가중 대비 상대 성과는 종목 집중의 간접 증거다. 구성 종목 자료가 있으면 같은 모집단의 상승·하락 비중을 계산한다. |
| 장기채 가격 하락과 채권 변동성이 같이 나타났나? | [FRED 2년물 국채금리](https://fred.stlouisfed.org/series/DGS2) · [10년물 국채금리](https://fred.stlouisfed.org/series/DGS10) · [FRED 10년물 실질금리](https://fred.stlouisfed.org/series/DFII10) · [FRED 10년물 물가보상](https://fred.stlouisfed.org/series/T10YIE) · [ICE MOVE 설명](https://developer.ice.com/fixed-income-data-services/catalog/ice-data-indices-move-index) | 단기·장기 금리의 변화, 명목·실질금리, 채권 내재변동성. MOVE 값이 없으면 같은 만기의 일별 금리 변화 표준편차 등 실현 지표를 사용하고 기간과 bp 단위를 밝힌다. 실현값과 옵션 내재값을 같은 계열로 잇지 않는다. |
| 신용시장에도 번졌나? | [ICE BofA 미국 투자등급 OAS](https://fred.stlouisfed.org/series/BAMLC0A0CM) · [미국 하이일드 OAS](https://fred.stlouisfed.org/series/BAMLH0A0HYM2) · [연준 초과채권프리미엄과 경기](https://www.federalreserve.gov/econresdata/notes/feds-notes/2016/recession-risk-and-the-excess-bond-premium-20160408.html) | OAS 수준과 bp 변화, 두 등급군의 방향, 필요시 BB·B·CCC나 업종. 월간 EBP는 발표 시점에 맞춰 쓴다. ETF 가격은 듀레이션·시장가격 괴리까지 반영하므로 OAS 대체 수치로 쓰지 않는다. |
| 하루짜리 담보·무담보 조달이 빡빡해졌나? | [NY Fed SOFR](https://www.newyorkfed.org/markets/reference-rates/sofr) · [레포 기준금리 방법론](https://www.newyorkfed.org/markets/reference-rates/additional-information-about-reference-rates) · [EFFR](https://www.newyorkfed.org/markets/reference-rates/effr) · [IORB](https://fred.stlouisfed.org/series/IORB) · [Fed CP](https://www.federalreserve.gov/releases/cp/) | SOFR·TGCR 간 차이, SOFR·EFFR의 정책 기준 대비 움직임, 각 레포 금리의 분포·거래량·관측일. IORB 이전에는 당시 적용된 정책 기준을 확인한다. CP는 등급·만기를 맞춘다. 분기말, 세금 납부, 국채 결제를 먼저 대조한다. 필요시 [BIS의 CIP 해설](https://www.bis.org/publ/qtrpdf/r_qt1609e.htm)로 통화·만기·호가 방향을 확인한다. 달러 환율만으로 달러 조달비용을 추정하지 않는다. |
| 거래를 체결하기 어려워졌나? | [NY Fed 국채 유동성 분석과 도표](https://libertystreeteconomics.newyorkfed.org/2025/11/how-has-treasury-market-liquidity-fared-in-2025/) · [FINRA 미 국채 TRACE 집계](https://developer.finra.org/news/new-trace-treasury-daily-and-monthly-aggregates-dataset) | 가능하면 같은 국채 만기·거래구간의 호가 스프레드·깊이·가격 충격. 공개 기관 도표는 보고서 관측 종료일까지 사용한다. TRACE 거래량은 거래 활동의 근거다. 그 수치로 당일 호가 깊이나 가격 충격을 수치화하지 않는다. |
| 여러 시장이 동시에 긴장했나? | [OFR FSI 및 구성](https://www.financialresearch.gov/financial-stress-index/) · [시카고 연은 NFCI](https://www.chicagofed.org/research/data/nfci/about) · [ECB CISS](https://data.ecb.europa.eu/data/datasets/ciss/data-information) | 대상권역, 발표 시차, 관측 빈도, 구성과 과거 개편을 확인한다. OFR FSI는 글로벌 시장의 스트레스, NFCI는 미국 금융여건이다. 합계 값보다 신용·조달·변동성 등 움직인 항목을 먼저 읽고, 이미 사용한 원지표와의 중복을 확인한다. |

## 한국 및 그 밖의 시장

| 질문 | 공개 출발점 | 확인할 항목 |
| --- | --- | --- |
| 코스피 약세가 일부 대형주에 몰렸나? | [KRX 정보데이터시스템](https://data.krx.co.kr/) | 코스피·코스닥, 업종과 종목별 등락, 필요시 코스피200 변동성지수. 시장별 종목 수와 보합·거래정지 처리 기준을 적는다. |
| 회사채·단기 조달·외환시장에도 전이됐나? | [한국은행 ECOS](https://ecos.bok.or.kr/) · [금융투자협회 채권정보센터](https://www.kofiabond.or.kr/) · [협회 최종호가수익률 정의](https://law.kofia.or.kr/service/law/detailArticlePrint.do?contentSeq=314662&historySeq=1811&seq=136) | 동일 만기의 국고채와 등급별 회사채 수익률 차이, CP·CD 금리의 만기와 등급, 원/달러 및 국채금리 변화. CP–CD는 각각 다른 발행 주체와 시장을 반영한다. 채권 거래대금은 거래 활동, 최종호가수익률은 고시 값이므로 실행 가능한 호가나 시장 깊이 판단에는 해당 자료가 필요하다. |
| 단기 불안과 중기 취약성이 같이 커졌나? | [한국은행 금융안정 스냅샷](https://snapshot.bok.or.kr/dashboard/A6) · [FSI·FVI 해설](https://www.bok.or.kr/portal/bbs/B0000347/view.do?menuNo=201106&nttId=10077975&pageIndex=1) | FSI와 FVI의 대상 기간과 최신 기준, 부문별 기여를 보고서에서 확인한다. FSI의 단계 기준은 한국은행 해당 지수에 적용한다. 이전 공표치로 당일 국내 시장 움직임을 대신하지 않는다. |

그 밖의 시장은 거래소·중앙은행·채권거래 보고기관에서 위 질문에 해당하는 현지 계열을 고른다. 세계 비교에는 OFR 등의 권역별 자료를 쓸 수 있으나, 미국 VIX와 SOFR은 그 자체의 대상과 통화 범위로 해석한다.
