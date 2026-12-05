# 위험예산

현금 비중과 위험의 출처를 먼저 정한다. 공분산과 비중이 있을 때 전체 변동성 `σ = √(wᵀΣw)`가 양수라면 자산 i의 변동성 기여는 `RCᵢ = wᵢ(Σw)ᵢ/σ`다. 기여도의 합은 `σ`다. 위험 비중은 `RCᵢ/σ`로 표시한다. 숏·헤지·음의 공분산 때문에 어떤 기여가 음수일 수 있다.

| 목적 | 방법과 확인할 값 |
|---|---|
| 큰 자산군의 위험을 고르게 | 동일위험기여(ERC) 또는 합계 100%인 지정 위험예산에 맞춘다. 어떤 위험을 (변동성, 요인, 손실 등) 배분하는지 표시하고 최종 기여도 합과 목표 오차를 확인한다. |
| 데이터가 적고 단순 기준이 필요 | 역변동성 비중 `wᵢ ∝ 1/σᵢ`을 비교한다. 공통 상관 등의 특수 조건에서는 ERC와 일치할 수 있다. 실제 공분산으로 위험 비중을 다시 계산한다. |
| 비슷한 자산을 계층으로 묶고 싶다 | HRP 후보를 쓴다. 상관 거리·연결법, 자산 군집과 정렬, 재귀 분할에서 군집 내 역분산 포트폴리오의 분산을 통한 비중을 기록한다. 표본 기간과 거리·연결법을 바꿔 군집과 최종 비중이 얼마나 바뀌는지 확인한다. |

위험예산과 실제 자본 비중을 함께 제시한다. 목표 변동성에 맞춰 배율을 조정하면 현금, 차입·선물 롤, 증거금과 담보, 급락 시 재조정 규칙도 계산한다. 차입 없는 정책과 레버리지를 쓰는 정책을 비교할 때는 순비용과 손실 경로를 맞춘다. 채권 변동성과 주식–채권 상관이 동시에 오르는 스트레스를 포함한다. 포트폴리오의 베타와 공통 위험요인이 문제면 [팩터와 실질 노출](factor-exposure.md)도 읽는다.

## 근거

- Maillard, Roncalli, Teïletche (2010), *On the Properties of Equally-Weighted Risk Contribution Portfolios*. 공분산 기반 기여도와 역변동성 일치 조건. 공개 작업본의 판본을 밝힌다. [작업본 전체](https://www.alternativesoft.com/Manual%20Portfolio%20Construction%20-%20Risk%20parity%20portfolio%20Roncalli%202009.pdf) · [출판 DOI](https://doi.org/10.3905/jpm.2010.36.4.060)
- López de Prado (2016), *Building Diversified Portfolios that Outperform Out-of-Sample*. Tree clustering, quasi-diagonalization, recursive bisection과 논문의 비교 표본. [저자 원고](https://smallake.kr/wp-content/uploads/2020/04/SSRN-id2708678.pdf) · [출판 DOI](https://doi.org/10.3905/jpm.2016.42.4.059)
