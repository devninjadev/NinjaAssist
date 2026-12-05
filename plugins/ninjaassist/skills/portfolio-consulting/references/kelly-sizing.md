# 켈리와 포지션 크기

켈리는 반복 기회의 기대 로그 자산성장률을 최대화하는 기준이다. 순배당 `b`(승리 시 투자액 1당 순이익), 승률 `p`, 패율 `1−p`이며 실패 시 건 금액을 전부 잃는 이항 모형이면 `f* = (bp − (1−p))/b`다. 예컨대 1:1 순손익, 승률 55%이면 풀 켈리는 10%, 반 켈리는 5%다. 같은 손익에서 승률이 50%라면 0%, 48%라면 숏을 허용하지 않는 이항 모형에서 0%다. 배당률과 기대수익률을 구분한다.

주식·옵션이나 여러 포지션에서는 실현 가능한 순손익 시나리오 `r_s`와 확률 `p_s`로 `Σ p_s log(1+wᵀr_s)`를 비교한다. 현금 수익, 비용·차입, 갭, 비동시 체결과 상관을 반영한다. 확률이 양수인 모든 모형 시나리오에서 다음 자산이 양수로 유지되는지 확인하고, 시나리오 밖의 더 큰 손실 및 강제청산도 별도로 점검한다. 같은 날 겹치는 포지션은 하나의 손익으로 평가한다.

실제 포지션 크기를 논할 때는 독립된 표본, 거래 횟수·동시 노출, 비용 이후 우위, 손실분포와 추정오차를 확인한다. 비용·승률·꼬리손실을 다르게 둬 크기와 손실 경로가 얼마나 바뀌는지 보인다. 분할 켈리·현금 유지·낙폭 제한의 결과를 비교한다. 분할 비율만으로 목표 낙폭의 충족 여부를 판정하지 않고, 기간과 경로를 모의실험한다. 입력 근거가 없으면 가상 계산과 손익분기 우위까지만 제시한다. 손실 감내 여력과 예정 지출은 [상담](consultation.md)과 [위험 점검](risk-review.md)의 제약을 그대로 쓴다.

## 근거

- J. L. Kelly, Jr. (1956), *A New Interpretation of Information Rate*, pp. 917–926. 반복 기회, 로그 성장과 배당 가정을 확인한다. [Princeton 공개본](https://swh.princeton.edu/~wbialek/rome/refs/kelly_56.pdf)
- Thorp, *The Kelly Criterion in Blackjack, Sports Betting, and the Stock Market*. 이항 예시에서 여러 기회와 실제 금융 손익으로 확장하는 과정. [Harvard 공개 저자본](https://www.eecs.harvard.edu/cs286r/courses/fall12/papers/Thorpe_KellyCriterion2007.pdf)
- Busseti, Ryu & Boyd (2016), *Risk-Constrained Kelly Gambling*. 자산이 초기 자산의 주어진 수준 아래로 떨어질 확률과 그 제약의 보수적 상한을 구분한다. [Stanford 저자본](https://web.stanford.edu/~boyd/papers/pdf/kelly.pdf)
