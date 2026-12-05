# 고급 백테스트

공통 설정과 CSV 형식은 [입력과 체결 기준](engine.md)을 따른다. 가격이나 배당 기준이 다른 행을 직접 비교하면 리밸런싱이나 자산 전환 효과를 구분하기 어렵다. 비용과 평가 기간을 같게 놓고, 후보가 달라져도 결론이 유지되는 범위를 확인한다.

## 리밸런싱 민감도

`mode: "rebalance_sensitivity"`에 정적 `weights`와 비교할 `policies`를 지정한다. `benchmark`에는 비교할 단일 자산의 열 이름을 지정할 수 있다.

```json
{
  "mode": "rebalance_sensitivity",
  "source": "사용자 제공 종가",
  "currency": "USD",
  "price_basis": "분할·분배금 조정",
  "initial": 10000,
  "fee_bps": 5,
  "weights": {"SPY": 0.6, "AGG": 0.4},
  "policies": ["none", "monthly", "quarterly",
               {"frequency": "monthly", "anchor": "last", "offset": 2},
               {"frequency": "none", "band": 0.05}],
  "benchmark": "SPY"
}
```

정기 방식은 `daily`, `weekly`, `monthly`, `quarterly`, `semiannual`, `yearly`를 쓴다. `anchor`의 기본 `first`는 기간 첫 관측에서, `last`는 마지막 관측에서 `offset` 거래일만큼 안쪽으로 센다. 다음 기간의 데이터로 마감을 확인할 수 없는 마지막 묶음은 `last` 방식에서 제외한다. `band`는 목표 비중과 실제 비중의 절대 차이다. 5%p에는 0.05를 쓰고, 전일 종가에 기준을 넘긴 것을 확인한 뒤 다음 종가에서 실행한다. 이 객체는 일반 비교와 일시투자·DCA의 리밸런싱에도 쓸 수 있다. [Testfol.io 리밸런싱 민감도](https://testfol.io/guides/rebalancing-sensitivity/)

## 전술 그리드

`mode: "tactical_grid"`에 [전술 신호](engine.md#고정-비중과-조건부-전환)와 `grid`를 지정한다. 예를 들어 `"grid": {"lookback": [150, 200, 250], "lag": [1, 2]}`는 여섯 조합을 만든다. 낙폭 신호에서는 `threshold`도 비교할 수 있다. 후보는 가장 긴 신호 준비 기간을 충족한 같은 날에 시작한다. 최고 수익률의 조합이 인접 설정과 이후 표본에서도 견고한지 확인한다. [Testfol.io Tactical Grid Search](https://testfol.io/guides/tactical-grid-search/)

## 낙폭 구간별 일시투자와 DCA

`mode: "dca"`에 `"drawdown_filter": {"symbol": "SPY", "lookback": 252, "threshold": 0.1}`를 추가한다. 각 시작일 직전 종가가 그날까지의 252거래일 고점에서 10% 이상 낮았는지 확인한다. 출발 전에 관측할 수 없는 구간은 별도로 집계한다. `regimes`에서 전체 결과를 나누어 읽고 각 구간의 표본 수를 제시한다. [Testfol.io 일시투자·DCA](https://testfol.io/guides/lump-sum-vs-dca/)

## 신호에 따라 납입금 투자

`mode: "tactical_dca"`는 같은 돈을 같은 날짜에 받는 즉시매수 계좌와 대기매수 계좌를 비교한다. 기존 보유자산은 매도하지 않는다. 목표 비중은 신규 매수분에 적용한다.

```json
{
  "mode": "tactical_dca",
  "source": "사용자 제공 종가",
  "currency": "USD",
  "price_basis": "분할·분배금 조정",
  "start": "2023-01-01",
  "initial": 0,
  "monthly_contribution": 500,
  "weights": {"SPY": 1},
  "reserve": "BIL",
  "fee_bps": 5,
  "trigger": {"symbol": "SPY", "kind": "drawdown", "lookback": 252,
              "threshold": 0.1, "lag": 1, "when": "risk_off"},
  "max_wait_days": 90
}
```

월간 납입은 유효 구간의 각 달 첫 관측 종가에 들어온다. `contributions`에는 같은 구간의 실제 거래일과 일회성 납입액을 추가할 수 있다. 대기매수는 지연된 신호가 설정과 같아지면 대기잔고 전액을 쓴다. 최대 대기일을 정하면 신호가 없을 때도 기한에 도달한 납입분부터 다음 관측 종가에 산다. 잔고에서 매수자금으로 옮긴 금액은 계좌 내부 이동이다. 최대 대기일을 생략하면 미집행 금액이 종료 시점까지 남을 수 있다. 종료 평가액은 남은 대기잔고를 포함하고 비용은 투자자산 매수에 적용한다. [Testfol.io Tactical DCA](https://testfol.io/tactical-dca/)

## 블록 부트스트랩 몬테카를로

일반 비교 입력의 `mode`를 `"monte_carlo"`로 바꾼다. `"simulations": 500, "horizon": 252, "block_size": 21, "seed": 42`처럼 경로 수, 거래일 수, 연속 블록 길이와 난수 시드를 지정한다. 같은 경로는 전략마다 같은 역사 블록을 가져온다. 최초 매수비용은 한 번 적용하고, 이후에는 원장에서 관측한 시간가중 수익률을 블록 단위로 재표본추출한다. 종료 평가액과 최대낙폭의 분위수, 최초 원금 대비 손실 경로 비중을 확인한다.

이 실험은 관측된 전략 수익률의 순서를 바꿔 재생한다. 새 가격에서 매매 신호를 다시 평가하는 실험에는 별도 가격 경로와 재시뮬레이션이 필요하다. 초기자금과 기간의 비교를 위해 추가 납입 없이 구성한다. [Testfol.io Monte Carlo 방법론](https://testfol.io/guides/monte-carlo-portfolio-simulator/)


## 학습 이후 별도 구간에서 후보 검증

일반 비교 입력의 `mode`를 `"holdout"`로 바꾸고 ISO 날짜인 `train_end`와 `objective`를 지정한다. 목적함수는 `annualized_twr`, `sharpe`, `sortino`, `calmar`, `max_drawdown` 중 하나다. 기본값은 `annualized_twr`다. 최대낙폭에는 0에 가까운 값을 선호한다. `benchmark`를 지정하면 후보 순위에서 제외한다. 학습 종료일까지 확정된 수치로 후보를 하나 고르고, 이후 첫 공통 종가에 새 원금을 넣어 선택 후보와 벤치마크를 실행한다. 학습과 검증에 각각 최초 매수비용을 적용한다.

이 모드는 한 번 고른 후보를 검증 구간 내내 유지한다. 후보와 검증 종료일은 성과를 보기 전에 정한다. 검증 결과를 본 뒤 후보를 다시 고른 경우엔 새 기간을 따로 확보한다. [Testfol.io 워크포워드 방법론](https://testfol.io/walk-forward-optimization)
