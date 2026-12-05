# 상품 분석 문헌과 원자료

## 연구 및 방법론

| 원문과 읽을 위치 | 적용 | 적용 범위 |
| --- | --- | --- |
| Gorton, Hayashi & Rouwenhorst, *The Fundamentals of Commodity Futures Returns*. NBER 초고(2007) §2 식 (1)–(2), §3, 표 1. [공개 원문](https://www.nber.org/system/files/working_papers/w13249/w13249.pdf) | 보유비용과 편의수익, 선물곡선·재고의 관계, 실제 보유한 월물의 수익 계산을 확인한다. | 2006년까지 선물 기초통계 33개, 월별 재고 분석 31개 품목이다. 인접 월물의 비율은 이 스킬의 가격 차이와 정의가 다르다. 재고 지표를 전략에 쓰려면 §3.2의 전체 표본 추세 제거를 시점별 이용 자료로 다시 수행한다. |
| Kilian, *Not All Oil Price Shocks Are Alike*. 저자 공개본(2008) §2 도입부·§3.1, 식 (1). [공개 원문](https://www.bancaditalia.it/pubblicazioni/altri-atti-seminari/2009/Kilian_230209.pdf?language_id=1) | 원유 공급, 세계 산업 수요, 원유 고유 수요를 경쟁 가설로 둔다. | 저자 모형은 월별 자료와 동시적 반응에 대한 식별 가정을 사용한다. 주간 데이터로 적용할 때는 가설 점검으로 제시한다. |
| EIA, *Weekly Petroleum Status Report*, Appendix B의 추정 절차와 Table 1 주석. [Appendix B](https://www.eia.gov/petroleum/supply/weekly/pdf/appendixb.pdf) · [WPSR](https://www.eia.gov/petroleum/supply/weekly/) | 원유 수급표의 단위·조정값, 제품 공급량, 주간 조사와 월간 계열을 대조한다. | 미국 주간 수치의 관측·추정 구분과 대상 범위를 확인한다. |
| USDA ERS, *USDA Outlook Process*의 자료 수집과 전망 작성 절차. [방법론 본문](https://www.ers.usda.gov/topics/farm-economy/commodity-outlook/usda-outlook-process) | WASDE 작물 대차표 수정에 쓰인 조사·수출·기상과 전문가 판정을 추적한다. | 전망을 검증할 때 발표된 회차와 생산·사용의 대상 작기를 유지한다. |
| IEA, *Global Critical Minerals Outlook 2025*, §2 및 *Critical Minerals Data Explorer*. [보고서의 해당 장](https://www.iea.org/reports/global-critical-minerals-outlook-2025/overview-of-outlook-for-key-minerals) | 광산·정련과 수요 시나리오를 단계별로 비교하고 발표 프로젝트가 가진 공급 잠재력을 확인한다. | 시나리오, 발표 사업의 가동 조건, 1차 공급 필요량과 총수요의 정의를 표시한다. |
| USGS, *Mineral Commodity Summaries 2026* v1.3, 부록 A–C와 각 품목의 *World Mine Production and Reserves*. [보고서](https://pubs.usgs.gov/publication/mcs2026) · [데이터](https://www.usgs.gov/data/mineral-commodity-summaries-2026-data-release) | 품목별 생산·매장량과 단위를 확인한다. | 채굴량과 정련량, 신고값과 추정값의 범위가 다를 수 있다. |
| S&P DJI, *S&P GSCI Methodology*의 *Calculation of the S&P GSCI and Related Indices*, *Commodity Index Mathematics Methodology*의 *Production Weighted Indices*와 *Other Derived Indices*. [지수 방법론](https://www.spglobal.com/spdji/en/documents/methodologies/methodology-sp-gsci.pdf) · [산식 원문](https://www.spglobal.com/spdji/en/documents/methodologies/methodology-commodity-index-math.pdf?force_download=true) | 계약·롤 가중치와 지수별 수익 산식을 재현한다. | 다른 지수와 실제 상품에는 각자의 방법 문서와 해당 시점 판본을 적용한다. |
| CFTC, *Disaggregated Explanatory Notes*. [분류 본문](https://www.cftc.gov/MarketReports/CommitmentsofTraders/DisaggregatedExplanatoryNotes/index.htm) | Producer/Merchant 등 시장참가자 유형과 미결제약정 범위를 확인한다. | 분류는 보고서 정의를 따른다. 보유자의 거래 동기를 추정할 때 현물 근거가 추가로 필요하다. |

## 원자료를 고르는 곳

| 필요한 값 | 첫 조회처 | 비교할 때 확인할 것 |
| --- | --- | --- |
| 월별 원자재 벤치마크·분류·장기 가격 | [World Bank Pink Sheet](https://www.worldbank.org/en/research/commodity-markets) | 워크북의 설명과 기준 인도지·단위. 일별 정산가와 월평균의 차이. |
| 미국 원유·정제품·가스 | [EIA WPSR](https://www.eia.gov/petroleum/supply/weekly/) · [EIA 지하저장 가스](https://www.eia.gov/dnav/ng/ng_stor_wkly_s1_w.htm) | 재고의 상업·전략 범위, 관측주·공개일, 기간 합과 일평균. 글로벌 비교에는 별도 생산·수요 자료를 추가한다. |
| 작물 수급·생산·진척 | [USDA WASDE](https://www.usda.gov/about-usda/general-information/staff-offices/office-chief-economist/commodity-markets/wasde-report) · [USDA NASS Quick Stats](https://quickstats.nass.usda.gov/) | 작기·수확면적·단수·수출과 가공 항목. 최신 표와 직전 공개 판을 보관한다. |
| 금속 창고와 실물 가격 | [LME 재고 보고서](https://www.lme.com/en/Market-data/Reports-and-data/Warehouse-and-stocks-reports) · [World Gold Council 집계 정의](https://www.gold.org/goldhub/research/gold-demand-trends/gold-demand-trends-q2-2026/notes-definitions) | 전체·등록·취소 워런트, 보고 위치와 단위, 금 벤치마크와 수요 항목의 범위. |
| 커피·코코아·기타 상품 | [ICO 시장 정보](https://ico.org/resources/public-market-information/) · [ICCO 통계](https://www.icco.org/statistics/) · [ICE Coffee C 계약 명세](https://www.ice.com/products/15/Coffee-C-Futures) | 작기와 등급, 분쇄·재고·인수도 대상과 보고 범위. |
| 개별 월물·옵션·지수·상품 | 해당 거래소의 계약 명세·정산 자료, 지수 산식과 발행사 설명서 | 공표 시각, 만기·공휴일, 정산 방식·승수·통화. 접근 제한 시 확인된 대체 자료를 표시한다. |

통계나 문헌을 인용할 때는 문서 또는 원표의 판본, 절·쪽·표, 기준 시점, 필요한 경우 조회일을 기록한다. 예전 연구의 표본 밖으로 적용할 때는 식별 가정이나 예측 성능을 이번 자료에 맞춰 다시 확인한다.
