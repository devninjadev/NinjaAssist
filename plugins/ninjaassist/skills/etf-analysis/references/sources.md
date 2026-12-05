# ETF 자료 지도

미국과 한국 상장 ETF를 중심으로 정리했다. 각 항목에는 어떤 공개 문서를 열고 무엇을 확인할지 적었다. 상품 수치와 세금은 질문의 기준일에 맞는 원문에서 확인한다.

## 질문별 출발점

| 질문 | 원자료와 확인 항목 |
| --- | --- |
| ETF가 인덱스펀드·뮤추얼펀드·ETN과 어떻게 달라? | [거래와 공시](#거래와-공시)에서 거래 방식, 운용 방식, 법적 구조를 각각 확인한다. |
| ETF 시장가격이 NAV와 왜 달라? 거래량이 적으면 못 팔아? | [거래와 공시](#거래와-공시)에서 지정참가회사의 설정·환매, 기초자산 유동성, 호가 스프레드와 괴리율을 확인한다. |
| VOO·VTI·VT는 어느 시장을 담아? VOO와 QQQ를 함께 들면 분산돼? | [지수와 보유종목](#지수와-보유종목)에서 투자 범위와 같은 날짜의 전체 보유 명세를 찾는다. [상품 비교](comparison.md)에서 비중 중복률과 합산 노출을 계산한다. |
| 같은 S&P 500 ETF인데 성과가 왜 달라? 비용은 어느 쪽이 낮아? | [거래와 공시](#거래와-공시)에서 투자설명서의 수수료 표와 NAV 수익률을 찾고 [질문별 분석 방법](methods.md)으로 지수·운용·거래 가격의 차이를 좁힌다. |
| 보글은 ETF를 왜 비판했어? 시장 전체 ETF를 적립해도 돼? | [장기 인덱스 투자 원문](#장기-인덱스-투자-원문)에서 보글이 비판한 상품과 거래 방식의 맥락을 읽는다. [장기 인덱스 투자](long-term.md)에서 자금 사용 시점과 보유 자산에 적용한다. |
| TQQQ·SQQQ·SOXL·SOXS·NVDL의 목표는 뭐야? 지수가 본전이면 3배 ETF도 본전이야? | [레버리지와 인버스](#레버리지와-인버스)에서 기초자산, 목표 배수와 부호, 재설정 기간을 확인한다. [상품 구조](structures.md)로 일별 경로를 계산한다. |
| 금리가 떨어지는데 채권 ETF가 왜 내려? 만기형은 뭐가 달라? | [채권과 분배금](#채권과-분배금)에서 듀레이션, 해당 만기의 금리, 신용 스프레드, 종료일과 최종 분배 조건을 확인한다. |
| SCHD와 JEPI의 분배율은 왜 달라? | [채권과 분배금](#채권과-분배금)에서 기초 전략과 분배 재원을 확인한다. 분배율, SEC 수익률, 분배금 재투자 총수익률의 정의를 맞춘다. |
| 버퍼 ETF를 출시 이후에 사면 얼마까지 방어돼? | [옵션과 선물, 기타 ETP](#옵션과-선물-기타-etp)에서 결과기간, 매수일 기준 남은 상승 한도와 하락 방어 구간을 찾는다. |
| 원유·VIX·비트코인 ETP는 현물을 따라? | [옵션과 선물, 기타 ETP](#옵션과-선물-기타-etp)에서 현물·선물·신탁·ETN을 구분하고 롤 일정과 신용위험을 확인한다. |
| ETF가 청산되면 언제까지 거래할 수 있고 청산금은 언제 나와? | [거래와 공시](#거래와-공시)의 운용사·거래소 공시에서 매매 종료와 지급 일정을 각각 확인한다. |
| 미국 직상장·국내 상장·UCITS ETF를 비교하면 세금과 환율이 어떻게 달라? | [한국 상장과 국경 간 투자](#한국-상장과-국경-간-투자)에서 펀드 소재지·상장지·통화·환헤지·투자자 거주지·계좌·귀속연도를 확인한다. |

## 거래와 공시

- **거래와 법적 구조.** ETF 입문에서 시장가격과 순자산가치(NAV), 지정참가회사(AP), 설정·환매, 괴리율을 읽는다. ETF와 뮤추얼펀드는 거래 방식부터 비교하고, 상품 신탁과 ETN은 구조와 발행사 신용위험을 확인한다. [Investor.gov ETF 입문](https://www.investor.gov/introduction-investing/general-resources/news-alerts/alerts-bulletins/investor-bulletins-24) · [펀드 비교](https://www.investor.gov/introduction-investing/general-resources/news-alerts/alerts-bulletins/characteristics-mutual-funds-exchange-traded-funds) · [ETP 분류](https://www.investor.gov/introduction-investing/investing-basics/glossary/exchange-traded-products-etps) · [ETN 안내](https://www.investor.gov/introduction-investing/general-resources/news-alerts/alerts-bulletins/investor-bulletins-50)
- **보수와 성과.** 운용사 상품 페이지나 EDGAR에서 투자설명서의 수수료 표를 연다. 총비용, 비용 감면, 감면 종료일을 확인한다. 성과표에서는 NAV·시장가격과 비교 지수의 수익률 기준을 맞춘다. 과거 시점은 당시 적용 중인 투자설명서와 이후 변경 공시를 구분한다. [EDGAR](https://www.sec.gov/edgar/search/) · [등록 양식 N-1A의 수수료·성과 항목](https://www.sec.gov/files/form-n-1a.pdf) · [SEC 펀드 비용 안내](https://www.investor.gov/introduction-investing/general-resources/news-alerts/alerts-bulletins/investor-bulletins/mutual-fund-and-etf-fees-and-expenses-investor-bulletin) · [주주보고서 안내](https://www.sec.gov/about/divisions-offices/division-investment-management/accounting-disclosure-information/adi-2024-14-tailored-shareholder-report-common-issues)
- **보유자산과 거래비용.** Rule 6c-11 적용 여부를 확인한다. 적용 상품은 운용사 웹 공시에서 보유자산, NAV, 시장가격, 괴리율, 30일 호가 스프레드 중앙값을 찾는다. 화면 거래량과 기초자산 유동성을 함께 본다. 괴리율은 NAV 대비 가격 차이이고, 스프레드는 매수·매도 호가 사이 간격이다. [SEC ETF Rule](https://www.sec.gov/investment/exchange-traded-funds-small-entity-compliance-guide) · [SEC 웹 공시 안내](https://www.sec.gov/about/divisions-offices/division-investment-management/accounting-disclosure-information/adi-2025-15-website-posting-requirements) · [Vanguard의 ETF 유동성 설명](https://advisors.vanguard.com/insights/article/why-etf-primary-market-liquidity-matters)
- **변경과 청산.** 미국은 운용사 공지와 EDGAR의 투자설명서 보충 문서, 한국은 한국거래소 KIND의 ETF 공시와 운용사 공지를 확인한다. 설정 중단, 마지막 거래, 상장폐지, 청산금 지급은 각각 날짜를 읽는다. [미국 청산 공시 예시](https://www.sec.gov/Archives/edgar/data/1655589/000165558926001234/c497.htm) · [KIND ETF 공시](https://kind.krx.co.kr/disclosure/disclosurebystocktype.do?method=searchDisclosureByStockTypeEtf)

## 지수와 보유종목

- **미국 대형주·미국 전체·글로벌.** VOO는 Vanguard 상품 문서와 S&P 방법론을 함께 열어 대상 시장과 편입 규칙을 확인한다. VTI는 적용일의 상품 문서와 명칭 변경 공지를 대조한다. VT는 해당 펀드의 벤치마크를 확인하고 MSCI ACWI IMI 같은 별도 비교 지수의 시장 범위와 구분한다. [VOO](https://advisors.vanguard.com/investments/products/voo/vanguard-sp-500-etf) · [S&P 미국 지수 방법론](https://www.spglobal.com/spdji/en/methodology/article/sp-us-indices-methodology/) · [VTI](https://advisors.vanguard.com/investments/products/vti/vanguard-total-stock-market-etf) · [Vanguard 명칭 변경 공지](https://externalcrewnet.vanguard.com/content/corporatesite/us/en/corp/who-we-are/pressroom/press-release-vanguard-to-update-names-of-us-equity-index-funds-tracking-morningstar-indexes-042926.html) · [VT](https://advisors.vanguard.com/investments/products/vt/vanguard-total-world-stock-etf) · [MSCI ACWI IMI](https://www.msci.com/indexes/index/664204/msci-acwi-imi-index)
- **전체 보유 명세.** 운용사 상품 페이지의 Portfolio 또는 Holdings에서 전체 명세를 찾는다. 공통 보유일 기준으로 종목 식별자와 비중을 맞춘다. 운용사 자료를 열 수 없으면 해당 펀드의 공개 N-PORT나 주주보고서에서 같은 날짜의 명세를 찾는다. 상위 종목만 있으면 확인 범위를 밝힌다. [Vanguard VOO](https://advisors.vanguard.com/investments/products/voo/vanguard-sp-500-etf) · [Invesco QQQ 보유 명세](https://www.invesco.com/qqq-etf/en/about.html) · [SEC N-PORT](https://www.sec.gov/data-research/sec-markets-data/form-n-port-data-sets)
- **집중도와 팩터.** QQQ는 Nasdaq의 편입·비중 조정 규칙을 확인한다. 팩터 ETF는 QUAL 같은 예에서 선별 지표와 비중 공식을 확인한다. ETF 보유 수가 늘어도 공통 종목의 비중이 높으면 집중도가 유지될 수 있다. [Nasdaq-100 방법론](https://beta.indexes.nasdaq.com/docs/methodology_NDX.pdf) · [FINRA 비전통 지수 안내](https://syndication.finra.org/content/look-non-traditional-indexes-and-funds-track-them) · [iShares QUAL 팩트시트](https://www.ishares.com/us/literature/fact-sheet/qual-ishares-msci-usa-quality-factor-etf-fund-fact-sheet-en-us.pdf)

## 장기 인덱스 투자 원문

- **보글의 발언.** 2004년 Brinson Lecture 15쪽 전후에서 넓은 분산, 낮은 비용, 낮은 회전율의 근거와 좁은 지수 및 빈번한 거래에 대한 비판을 읽는다. 다른 발언을 인용하면 아카이브에서 행사와 날짜를 확인한다. [보글 강연](https://boglecenter.net/wp-content/uploads/JCB_Brinson0404.pdf#page=15) · [보글 아카이브](https://boglecenter.net/bogle-archive/)
- **적립과 자산배분.** 투자기간과 인출 시점은 SEC 자산배분 안내에서 확인한다. 미국 전체 주식, 미국 외 전체 주식, 미국 채권을 담는 3펀드 구성은 Bogleheads 커뮤니티의 구현 사례다. 액티브·패시브를 비교할 때는 Sharpe의 비용 전후 산술과 SPIVA의 비교군·평가기간·생존편향 처리 범위를 읽는다. 생활 자금·부채 관리가 질문의 일부라면 MyMoney.gov의 정부 교육 자료도 활용한다. [SEC 자산배분 안내](https://www.investor.gov/additional-resources/general-resources/publications-research/info-sheets/beginners-guide-asset) · [Bogle Center 3펀드 설명](https://boglecenter.net/bogleheads-chapter-series-allan-roth/) · [Sharpe 원문](https://web.stanford.edu/~wfsharpe/art/active/active.htm?s=09) · [SPIVA 방법론](https://www.spglobal.com/spdji/en/research-insights/spiva/about-spiva/) · [MyMoney.gov](https://www.mymoney.gov/federal-financial-literacy-resources)

## 레버리지와 인버스

- **목표와 계산.** SEC와 FINRA 안내에서 목표 기간과 복리를 읽는다. 공시 목표와 같은 기간의 기준자산 수익률로 이론값을 만들고 실제 NAV 성과와 비교한다. 여러 날의 기초자산 누적 수익률에 목표 배수를 한 번 곱하는 방식으로 일일 재설정 상품의 성과를 계산하지 않는다. 실현 변동성과 비용까지 설명할 때는 Avellaneda와 Zhang의 모형을 참고한다. [SEC 레버리지·인버스 안내](https://www.investor.gov/introduction-investing/general-resources/news-alerts/alerts-bulletins/investor-alerts/sec) · [FINRA 안내](https://syndication.finra.org/content/lowdown-leveraged-and-inverse-exchange-traded-products) · [Avellaneda와 Zhang 논문](https://math.nyu.edu/inmemoriam/avellaneda/SIAMLETFS.pdf.pdf#page=5)
- **상품 확인.** TQQQ·SQQQ는 ProShares, SOXL·SOXS는 Direxion, NVDL은 GraniteShares의 투자설명서를 연다. 기초지수나 단일 주식, 목표의 부호·배수·기간, 비용 차감 기준과 파생상품을 확인한다. 과거 공시를 현재 조건으로 적용하기 전에 최신 문서를 찾는다. [TQQQ](https://www.proshares.com/our-etfs/leveraged-and-inverse/tqqq) · [SQQQ](https://www.proshares.com/our-etfs/leveraged-and-inverse/sqqq) · [SOXL·SOXS](https://www.direxion.com/product/daily-semiconductor-bull-bear-3x-etfs) · [NVDL 운용사 문서](https://graniteshares.com/etfs/nvdl/) · [NVDL 497K 공시 예시](https://www.sec.gov/Archives/edgar/data/1689873/000149315226049033/form497k.htm) · [SEC 단일종목 ETP 안내](https://www.investor.gov/statement-single-stock)

## 채권과 분배금

- **금리와 만기.** 운용사 문서에서 평균 듀레이션, 잔존만기, 신용등급, 환헤지, 만기형 ETF의 종료일과 최종 분배 조건을 확인한다. 시계열은 펀드가 노출된 만기·시장과 맞춘다. 미국 10년물 금리는 해당 구간을 볼 때 쓸 수 있는 예다. [iShares iBonds](https://www.ishares.com/us/strategies/bond-etfs/build-better-bond-ladders) · [SGOV 투자설명서](https://www.ishares.com/us/literature/summary-prospectus/sp-ishares-0-3-month-treasury-bond-etf-2-28.pdf) · [Vanguard BNDX 팩트시트](https://workplace.vanguard.com/assets/corp/fund_communications/pdf_publish/us-products/fact-sheet/F3711.pdf) · [FRED 미국 10년물 금리](https://fred.stlouisfed.org/series/GS10)
- **배당과 옵션 인컴.** SCHD의 배당주 선별 규칙과 JEPI의 주식·옵션 인컴 및 주식연계채권(ELN)을 확인한다. 분배율의 분자와 산정기간, 배당·옵션 프리미엄·자본이득·원금환급 등 분배 재원을 문서와 대조한다. [SEC 펀드 분배금 안내](https://www.investor.gov/introduction-investing/general-resources/news-alerts/alerts-bulletins/investor-bulletins/fund-distributions-investor-bulletin) · [SCHD](https://www.schwabassetmanagement.com/products/schd) · [JEPI 팩트시트](https://am.jpmorgan.com/content/dam/jpm-am-aem/americas/us/en/literature/fact-sheet/etfs/FS-JEPI.pdf) · [Cboe BXM 지수](https://www.cboe.com/us/indices/dashboard/BXM/)

## 옵션과 선물, 기타 ETP

- **버퍼.** 결과기간 시작일과 종료일, 기준자산, 비용 반영 방식, 매수 시점의 남은 상승 한도와 방어 조건을 운용사 페이지와 투자설명서에서 확인한다. 기간 도중 매도하는 경우에도 조건이 달라진다. [Innovator Defined Outcome ETF](https://www.innovatoretfs.com/define/) · [중도 매수 예시](https://www.innovatoretfs.com/pdf/defined_outcome_understanding_your_experience.pdf)
- **원유·변동성·가상자산.** 운용사 공시에서 실제 보유한 현물, 선물 계약월과 롤 일정, 담보를 확인한다. VIX 지수와 VIX 선물, 현물 신탁과 선물 전략의 수익 경로를 따로 본다. [CFTC 원자재 ETP 안내](https://www.cftc.gov/LearnAndProtect/AdvisoriesAndArticles/CustomerAdvisory_CommodityETPs.htm) · [USCF USO](https://www.uscfinvestments.com/uso) · [FINRA 변동성 ETP 안내](https://syndication.finra.org/content/know-you-invest-volatility-linked-exchange-traded-products) · [SEC 비트코인·이더 ETP 안내](https://www.investor.gov/introduction-investing/general-resources/news-alerts/alerts-bulletins/investor-bulletins/ETPBulletinSeptember2024)

## 한국 상장과 국경 간 투자

- **국내 ETF.** 한국거래소에서 기초지수·순자산가치·괴리율을 보고 운용사 보유 명세나 금융감독원 공시에서 자산·보수·환헤지를 확인한다. 레버리지 상품의 사전교육·예탁금은 적용일의 기관 안내를 대조한다. [KRX ETP](https://m.krx.co.kr/contents/02/0204/020401/JHPETP020401M01.jsp) · [KRX 데이터](https://data.krx.co.kr/) · [DART](https://dart.fss.or.kr/) · [금융위원회 상품 안내](https://www.fsc.go.kr/po010101/86910) · [금융투자협회 사전교육](https://secure.kifin.or.kr/common/edu/1/detail.do)
- **계좌와 세금.** 국내 상장 해외 ETF와 해외 직상장은 계좌에서 거래할 수 있는지부터 확인한다. 비교에는 세법상 거주지·펀드 소재지·계좌·귀속연도를 명시한다. 국내 세금은 당시 법령과 국세청 안내를, 미국 원천징수는 IRS의 비거주자 안내와 적용 조약을 확인한다. 질의회신은 사실관계가 맞는 경우의 참고 자료로 쓴다. [KRX ETF 세금제도](https://regulation.krx.co.kr/contents/RGL/03/03060105/RGL03060105.jsp) · [국세청 ETF 질의회신](https://taxlaw.nts.go.kr/qt/USEQTA002P.do?ntstDcmId=200000000000004867) · [국세청 국외주식 자료](https://www.nts.go.kr/nts/na/ntt/selectNttInfo.do?mi=2201&nttSn=1350890) · [IRS 미국 비거주자 원천징수](https://www.irs.gov/individuals/international-taxpayers/federal-income-tax-withholding-and-reporting-on-other-kinds-of-us-source-income-paid-to-nonresident-aliens)
- **UCITS·해외 상장 단위.** CSPX와 VOO처럼 비슷한 지수의 상품을 비교할 때는 ISIN, 펀드 소재지, 상장 통화, 분배 또는 재투자 방식, 환헤지 유무를 확인한다. ETF가 거래되는 통화와 기초자산의 통화 노출을 구분한다. [ESMA UCITS ETF 가이드](https://www.esma.europa.eu/document/guidelines-etfs-and-other-ucits-issues) · [iShares CSPX](https://www.ishares.com/uk/individual/en/products/253743/ishares-core-sp-500-ucits-etf-usd-acc-fund) · [Vanguard VOO](https://advisors.vanguard.com/investments/products/voo/vanguard-sp-500-etf)

## 매체 조사에서 확인한 분석 관점

| 조사한 자료 | 분석에 적용할 내용과 공개 검증 경로 |
| --- | --- |
| WSJ ETF 입문, Bloomberg 설정·환매 사례 | 투자자의 거래소 매매와 지정참가회사의 설정·환매를 구분한다. 차익거래가 괴리를 줄이는 경로와 기초 시장이 닫혀 괴리가 벌어질 수 있는 조건을 확인한다. [Investor.gov ETF 입문](https://www.investor.gov/introduction-investing/general-resources/news-alerts/alerts-bulletins/investor-bulletins-24) · [SEC 웹 공시 안내](https://www.sec.gov/about/divisions-offices/division-investment-management/accounting-disclosure-information/adi-2025-15-website-posting-requirements) |
| MarketWatch 보유종목 및 개별주식·ETF 비교 | 상품명이나 종목 수만으로 분산을 판단하면 상위 보유종목과 공통 비중을 놓칠 수 있다. 전체 보유 명세를 같은 날짜로 맞춰 합산 노출을 확인한다. [Invesco QQQ 보유 명세](https://www.invesco.com/qqq-etf/en/about.html) · [SEC 자산배분 안내](https://www.investor.gov/additional-resources/general-resources/publications-research/info-sheets/beginners-guide-asset) |
| Barron's ETF 시장 기사, Investopedia 입문·레버리지·추적오차·청산 자료 | 광범위 지수형, 액티브, 레버리지, 현물 신탁을 먼저 식별한다. 운용 성과와 거래가격 차이를 나누고 레버리지 목표 기간과 상품별 종료 일정을 확인한다. [SEC ETP 분류](https://www.investor.gov/introduction-investing/investing-basics/glossary/exchange-traded-products-etps) · [FINRA 레버리지 안내](https://syndication.finra.org/content/lowdown-leveraged-and-inverse-exchange-traded-products) · [Fidelity 추적차이 설명](https://www.fidelity.com/learning-center/investment-products/etf/tracking-error) · [EDGAR 청산 공시 예시](https://www.sec.gov/Archives/edgar/data/1655589/000165558926001234/c497.htm) |
