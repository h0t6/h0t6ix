# Bithumb Trading Bot 2026 Dashboard

빗썸 자동매매를 **실전형 구조(필수 + 있으면 좋은 기능)**로 시작할 수 있게 만든 샘플 프로젝트입니다.

## 포함 기능

### 필수 기능
- 실시간(모의) 시세 생성 및 캔들 데이터 관리
- 2026 트레이더들이 자주 참고하는 핵심 지표
  - EMA(9/21)
  - RSI(14)
  - MACD(12,26,9)
  - Bollinger Bands(20, 2σ)
  - ATR(14)
- 매수/매도 시그널 엔진
- 리스크 관리
  - 포지션 크기(리스크 기반)
  - 손절/익절
  - 일일 최대 손실 제한
- 주문/체결 로그
- 웹 GUI 대시보드

### 있으면 좋은 기능
- 전략 파라미터 실시간 업데이트(API)
- 건강 상태(health), 전략 상태(status) 모니터링
- 시그널 근거(reason) 표기
- 모의/실전 모드 분리 설계(현재는 모의 실행)

## 실행 방법

```bash
python3 server.py
```

브라우저에서 `http://localhost:8000` 접속.

## 테스트

```bash
python3 -m unittest discover -s tests -p 'test_*.py'
```

## 구조

- `server.py`: 표준 라이브러리 HTTP 서버 + API
- `trading_bot/indicators.py`: 기술지표 계산
- `trading_bot/engine.py`: 시그널/리스크/체결 로직
- `web/`: GUI 대시보드
- `tests/`: 지표/엔진 테스트

## 주의

실거래 API 연동 전, 반드시 아래를 추가하세요.
- API 키 보안 저장
- 주문 재시도/예외 처리
- 레이트리밋 대응
- 거래소 수수료/슬리피지 반영
- 포지션/잔고 동기화 검증
