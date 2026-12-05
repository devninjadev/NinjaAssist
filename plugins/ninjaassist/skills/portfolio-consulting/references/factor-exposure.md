# 팩터와 실질 노출

ETF와 직접 보유 자산에서 공통 노출을 펼친다. 동일 기준일·분모라면 종목 j의 실질 비중은 직접 비중에 각 펀드 비중과 그 펀드의 j 편입 비중을 곱한 값을 더해 얻는다. 예를 들어 직접 보유 8%, ETF 투자 비중 40%, 해당 ETF 안의 동일 종목 비중 10%라면 합산 12%다. 공시일과 보유 기준일을 적고 레버리지, 공매도, 선물·스왑 노출을 시장가치 비중과 구별한다. 환헤지 계약도 포함한다. 주식보상과 고용소득 등 계좌 밖 위험은 별도로 설명한다.

팩터 진단에는 보유 기반 노출과 수익률 회귀를 구분한다. 예를 들어 초과수익률 회귀에서 시장·규모·가치 요인의 수익률과 포트폴리오 관측 기간·통화·빈도·무위험수익률을 맞춘다. 모멘텀이나 수익성·투자를 더할 때는 그 요인의 산출 방식과 적용 시장을 확인한다. 계수, 표본 기간, 롤링 안정성과 잔차를 함께 본다. 보유내역과 추정 베타가 충돌하면 시점 차이, 환효과, 팩터 정의와 움직이는 보유 비중을 살핀다.

팩터를 기울이는 배분은 정책 벤치마크 대비 목표 노출과 허용 추적오차, 구현 상품, 회전율과 비용으로 비교한다. 국면과 표본을 바꿔 검증하고 동일 종목·섹터·통화에 중첩된 팩터를 점검한다. 특히 전략지수 팩터명과 연구용 팩터 수익률의 구성법을 대조한다. 펀드 보유 명세와 지수 규칙은 [ETF 분석](../../etf-analysis/SKILL.md)에 연결한다.

## 근거

- Fama & French (1993), *Common Risk Factors in the Returns on Stocks and Bonds*. 주식·채권 팩터를 만드는 포트폴리오와 회귀의 종속변수·요인 정의를 확인한다. [논문 DOI](https://doi.org/10.1016/0304-405X%2893%2990023-5) · [French 원자료와 산식](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html)
- CFA Institute, *Active Equity Investing: Portfolio Construction*. 목표와 벤치마크에 상대적인 팩터 노출, 추적오차와 투자 제약을 확인한다. [공개 학습자료](https://www.cfainstitute.org/insights/professional-learning/refresher-readings/2026/active-equity-investing-portfolio-construction)
