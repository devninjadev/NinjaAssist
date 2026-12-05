# 산업 분석의 공개 원자료

아래 문헌의 방법을 현재 질문에 맞춰 적용한다. 통계나 사례에서 현재 시장을 판단할 때는 관측일과 범위가 맞는 원자료를 다시 확인한다. 수치가 필요한데 직접 자료를 얻지 못하면 대리지표의 정의와 빠진 범위를 기록한다.

## 밸류체인과 산업 간 의존

| 출발점 | 원문에서 확인할 부분 | 분석에 적용할 때 |
|---|---|---|
| Gereffi, Humphrey & Sturgeon (2005), *The Governance of Global Value Chains*. [게재본 PDF](https://unstats.un.org/unsd/trade/s_geneva2011/refdocs/RDs/Governance%20of%20GVCs%20%28Gereffi%20-%20Feb%202005%29.pdf) | §3의 표 1과 그림 1, §4의 표 2와 산업 사례. 거래 복잡성, 사양의 명문화 가능성, 공급자 역량으로 거래 관계를 설명한다. | 산업에 고정된 유형을 붙이는 대신 공정 간 거래를 본다. 공동 설계, 표준화, 공급사 이동이 구매자와 공급자의 협상력을 어떻게 바꾸는지 조사한다. |
| OECD (2025), *Mapping the Semiconductor Value Chain*. [원문 PDF](https://www.oecd.org/content/dam/oecd/en/publications/reports/2025/06/mapping-the-semiconductor-value-chain_5ba52971/4154cdbf-en.pdf) | §2의 그림 2.1–2.2로 단계와 노드를 잡는다. §3의 무역·산업연관 방법, 부록 A·C·D의 데이터 범위와 품목 코드를 확인한다. | 공정 지도와 통계 분류를 대조하는 사례다. 설계·후공정 자료의 공백이나 HS 코드가 묶는 제품을 표시한다. 보고서의 과거 무역 집중도를 현재 기업 점유율로 옮기지 않는다. |
| [OECD ICIO](https://www.oecd.org/en/data/datasets/inter-country-input-output-tables.html), [OECD TiVA 지표 설명서](https://stats.oecd.org/wbos/fileview2.aspx?IDFile=2143f34e-6feb-41a9-abaf-cb52132608c4) | 설명서 §2의 작성 범위, §6의 지표 정의·비교 유의점, 부록 A의 산업분류를 확인한다. | 직접 수입과 제3국을 경유한 산업 노출, 중간재 교역과 최종 수요에 포함된 부가가치를 구분한다. 특정 제품·공장을 분석할 때는 더 세분된 증거가 필요하다. |
| [한국은행 기준년 산업연관표](https://www.bok.or.kr/portal/bbs/P0001588/view.do?menuNo=200457&nttId=10087143), [미 BEA 투입산출표 안내](https://www.bea.gov/resources/guide-interactive-industry-input-output-accounts-tables) | 공급표·사용표, 국산·수입 구분과 가격 평가 기준을 먼저 읽는다. 연장표 또는 개정 여부를 확인한다. | 한 국가의 산업 간 투입 구조를 볼 때 사용한다. 기준연도의 금액 비중만 놓고 공급 차질 때 줄어들 물량을 단정하지 않는다. |

## 수요·공급과 재고

| 질문 | 공개 원자료 | 확인할 항목 |
|---|---|---|
| 한국의 생산·출하·재고·가동률은 같은 방향으로 움직이나? | [KOSIS 광업제조업동향조사](https://sso.kosis.kr/serviceInfo/newContrainDataDetail.do?boardIdx=1970002&boardOrgId=101) | 산업별 지수와 품목별 물량의 범위가 다르다. 내수·수출 출하, 재고율, 생산능력·가동률의 기준연도와 계절조정 여부를 맞춘다. |
| 미국 제조업에서 주문이 실제 출하와 함께 늘었나? | [Census M3 정의](https://www.census.gov/manufacturing/m3/definitions/index.html), [M3 발표](https://www.census.gov/manufacturing/m3/current/index.html), [연준 G.17의 생산능력 산정](https://www.federalreserve.gov/releases/G17/Meth/MethCap.htm) | M3 출하는 금액이고 신규 주문은 취소를 차감한다. 원재료·재공품·완제품 재고를 구분한다. G.17의 생산능력은 정상 휴지와 현실적인 작업 일정 등을 감안한 지속 가능한 최대 산출 개념이다. 공시된 설계능력과 기준을 맞춘다. |
| 수입이 줄었거나 한 나라에 의존하나? | [UN Comtrade](https://comtradeplus.un.org/), [관세청 수출입무역통계](https://tradedata.go.kr/cts/index.do), [OECD BTiGE 분류와 작성 방법](https://www.oecd.org/en/data/datasets/bilateral-trade-in-goods-by-industry-and-end-use-category.html) | 신고국, 거래 방향, 상대국 또는 원산지, HS 개정판과 코드 범위, 금액·순중량·수량, 재수출을 확인한다. 무역 금액이 늘면 가격과 물량을 나눠 본다. 재수출이나 중계무역이 중요하면 신고 상대국과 실제 생산지를 대조한다. |
| 발표한 설비가 언제 판매 가능한 물량을 내나? | [SEC EDGAR 원문 검색](https://www.sec.gov/edgar/search/), [기업 공시 자료 경로](../../company-analysis/SKILL.md), 생산자·고객사 발표, 인허가 기관의 사업 현황 | 발표·발주·건설·시험·인증·출하 날짜를 구분한다. 계획 물량과 공장별 생산량을 고객사 승인이나 운영 자료와 대조한다. 기업 한 곳의 공시로 산업 전체를 추산하면 포착 범위를 적는다. |

Rees & Rungcharoenkitkul (2021)의 BIS Bulletin 48은 납기와 가격 악화가 공급 차질, 최종 수요 회복, 재고 확보 주문에 의해 동시에 나타날 수 있음을 사례로 분석한다. 원문의 Figure 1과 채찍효과 논의를 따라 최종 판매, 상류 주문, 재고와 납기를 같은 기간에 비교한다. [BIS 원문과 부록](https://www.bis.org/publications/bulletin-48-bottlenecks-causes-and-macroeconomic-implications)

## 경쟁 구도와 병목

| 출발점 | 원문에서 확인할 부분 | 분석에 적용할 때 |
|---|---|---|
| Porter (2008), *The Five Competitive Forces That Shape Strategy*. [저자 원문 PDF](https://www.uniba.it/it/docenti/somma-ernesto/porter_5_forces_2008.pdf), [HBS 공개 안내](https://www.isc.hbs.edu/strategy/business-strategy/Pages/the-five-forces.aspx) | *Industry Analysis in Practice*와 *Defining the Relevant Industry*. 경쟁이 수익성에 영향을 주는 방식과 경기 순환을 확인한다. | 경쟁 요인을 나열하는 데 그치지 않고 관측할 가격·계약·비용·진입 사례로 연결한다. 단기 호황기 마진으로 구조적 수익성을 설명하지 않는다. |
| U.S. DOJ·FTC (2023), *Merger Guidelines*. [시장 범위 §4.3](https://www.justice.gov/atr/merger-guidelines/tools/market-definition), [점유율 §4.4](https://www.justice.gov/atr/merger-guidelines/tools/market-shares), [HHI §2.1](https://www.justice.gov/atr/merger-guidelines/applying-merger-guidelines/guideline-1) | 구매자의 대체 가능성, 제품·지역 경계, 매출·물량·생산능력 분모, HHI 정의를 확인한다. | 경쟁시장의 기업 HHI, 수입 원산지의 국가 HHI, 구매자 HHI를 각각 표기한다. 0–1 척도와 0–10,000 척도를 비교할 때는 단위를 변환한다. |
| OECD (2025), *Supply Chain Resilience Review*. [제3장 원문](https://www.oecd.org/en/publications/oecd-supply-chain-resilience-review_94e3a8ea-en/full-report/understanding-trade-dependency-and-the-impacts-of-disruptions_b1b5743d.html) | §3.2와 그림 3.4에서 투입의 중요성, 차질 가능성, 대체 제약을 본다. | 집중도는 조사할 거래를 고르는 신호다. 재고가 소진되기 전에 대체 공급자가 해당 규격을 인도할 수 있는지 확인한다. |
| 미 상무부 (2022), 반도체 공급망 RFI. [발표 원문](https://www.commerce.gov/news/blog/2022/01/results-semiconductor-supply-chain-request-information), [상무부 공식 공지 사본](https://content.govdelivery.com/accounts/USDOC/bulletins/3077a09) | 결과의 Figure 2와 제품별 제약, 응답 표본의 범위를 읽는다. 원문이 열리지 않으면 공식 공지에서 가동률·재고·품목 제약을 확인한다. | 재고일수와 웨이퍼 생산 여력을 규격별로 대조하는 역사적 사례다. 자발적으로 응답한 구매자가 보고한 품목을 전체 시장에 일반화하지 않는다. |
| Berkeley Lab (2025), *Queued Up: 2025 Edition*. [프로젝트 자료](https://emp.lbl.gov/publications/queued-2025-edition-characteristics), [보고서 PDF](https://emp.lbl.gov/sites/default/files/2025-12/Queued%20Up%202025%20Edition%20-%2012.15.2025.pdf) | 2024년 말 기준 대기, 철회, 접속 계약, 상업 가동을 구분하고 요청연도별 완료율의 분모를 본다. | 접속 신청 용량을 공급 예정 물량으로 합산하기 전에 단계·철회·중복 여부를 확인한다. 과거 코호트의 실현율을 현재 개별 사업에 일률 적용하지 않는다. |
| UK CMA (2025), *Cloud Services Market Investigation*. [최종 보고서](https://assets.publishing.service.gov.uk/media/688b8891fdde2b8f73469544/final_decision_report.pdf) | 제3장의 제품·지역 시장 정의, 제6장의 기술적 장벽과 데이터 반출 비용을 읽는다. | 서비스 산업의 대체 가능성은 실제 이전 비용과 기간, 고객 사용 방식으로 확인한다. 조사 시점과 적용 시장 밖의 업체에는 같은 결론을 자동 적용하지 않는다. |
