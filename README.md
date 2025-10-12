# LLM Server

**OpenAI API 통합 채팅 서버 (V1 + V2)**

FastAPI 기반의 채팅 서버로, OpenAI API를 활용한 대화형 AI 서비스를 제공합니다. 한국어 최적화 및 비용 효율적인 API 키 관리가 특징입니다.

## 🆕 V2 API 출시!

V2 API는 기존 범용 채팅 기능에 더해 **3가지 특화된 엔드포인트**를 제공합니다:
- **캐릭터 롤플레잉** (`/llm/v2/roleplay`) - 게임 NPC, 가상 캐릭터 대화
- **의도 분석** (`/llm/v2/intent-analysis`) - 사용자 메시지 의도 및 엔티티 추출
- **대화 요약** (`/llm/v2/conversation-summary`) - 다중 턴 대화 요약 및 토픽 추출

👉 **[V2 API 가이드 문서](docs/API_V2_GUIDE.md)** 참고

## 주요 특징

### V1 API (기존)
- **유연한 API 키 관리**: 사용자 제공 키와 서버 키 간 자동 전환
- **비용 추적**: 토큰 사용량 기반 실시간 비용 계산
- **대화 히스토리**: 컨텍스트 유지를 위한 대화 기록 관리
- **시스템 모니터링**: CPU, 메모리 등 시스템 리소스 모니터링
- **한국어 최적화**: 한국어 환경에 특화된 프롬프트 처리

### V2 API (신규)
- **캐릭터 롤플레잉**: 페르소나 기반 몰입감 있는 대화, 감정 & 행동 분석
- **의도 분석**: NLU 엔진, 의도 분류 + 엔티티 추출 + 감정 분석
- **대화 요약**: 긴 대화 압축, 주요 토픽 & 감정 흐름 추출
- **독립적인 서비스**: 각 기능별 전용 서비스 아키텍처

## 빠른 시작

### 1. 환경 설정

```bash
# 의존성 설치
pip install -r requirement.txt

# 환경 변수 설정
cp env.example .env
```

### 2. 서버 실행

```bash
# 개발 환경
python app.py

# 프로덕션 환경 (Docker)
docker-compose up --build
```

### 3. API 테스트

```bash
# 서버 상태 확인
curl http://localhost:8080/api/v1/

# API 문서 확인
open http://localhost:8080/docs
```

## API 사용법

### V1 API - 기본 채팅 요청

```python
import requests

response = requests.post("http://localhost:8080/api/v1/chat", json={
    "request_id": "unique_session_id",
    "user_prompt": "Python의 특징을 설명해주세요.",
    "system_prompt": "당신은 친절한 프로그래밍 튜터입니다.",
    "max_tokens": 1000,
    "temperature": 0.7,
    "model": "gpt-4o-mini"
})

result = response.json()
print(result['output_text'])
```

### V2 API - 캐릭터 롤플레잉

```python
response = requests.post("http://localhost:8080/llm/v2/roleplay", json={
    "character_name": "루나",
    "character_persona": "밝고 쾌활한 고양이 소녀. '냥'을 자주 붙인다.",
    "character_emotion": "기쁨",
    "user_prompt": "안녕! 오늘 뭐 하고 있어?",
    "temperature": 0.8
})

result = response.json()
print(result['character_response'])
print(f"감정: {result['character_emotion']}")
```

### V2 API - 의도 분석

```python
response = requests.post("http://localhost:8080/llm/v2/intent-analysis", json={
    "user_prompt": "강남역에서 3시에 만나자",
    "extract_entities": True
})

result = response.json()
print(f"의도: {result['primary_intent']}")
print(f"엔티티: {result['extracted_entities']}")
```

### V2 API - 대화 요약

```python
response = requests.post("http://localhost:8080/llm/v2/conversation-summary", json={
    "conversation_history": [
        {"role": "user", "content": "안녕"},
        {"role": "assistant", "content": "안녕하세요"}
    ],
    "summary_length": "short",
    "include_topics": True
})

result = response.json()
print(f"요약: {result['summary_text']}")
print(f"토픽: {result['main_topics']}")
```

### 사용자 API 키 사용 (V1, V2 공통)

```python
response = requests.post("http://localhost:8080/llm/v2/chat", json={
    "user_prompt": "안녕하세요!",
    "openai_api_key": "sk-your-api-key",
    "use_user_api_key": True
})
```

## 프로젝트 구조

```
LLM Server/
├── app.py                   # FastAPI 애플리케이션 진입점
├── requirement.txt          # Python 의존성 패키지
├── env.example             # 환경 변수 설정 예시
├── docker-compose.yml      # Docker 컨테이너 설정
├── run_tests.py           # 테스트 실행 스크립트
├── sample.py              # API 사용 예시 코드
├── docs/
│   └── API_V2_GUIDE.md    # V2 API 상세 가이드 📘
├── tests/
│   ├── test_unit.py       # V1 단위 테스트
│   ├── test_scenarios.py  # V1 시나리오 테스트
│   └── test_v2_endpoints.py # V2 엔드포인트 테스트 🆕
└── src/
    ├── api/               # API 레이어
    │   ├── routes.py      # V1 채팅 API 엔드포인트
    │   ├── routes_v2.py   # V2 특화 API 엔드포인트 🆕
    │   ├── system_routes.py # 시스템 모니터링 API
    │   └── exception_handlers.py # 전역 예외 처리
    ├── services/          # 비즈니스 로직
    │   ├── chat_service.py          # 범용 채팅 서비스
    │   ├── roleplay_service.py      # 롤플레잉 서비스 🆕
    │   ├── intent_analysis_service.py # 의도 분석 서비스 🆕
    │   └── summary_service.py       # 대화 요약 서비스 🆕
    ├── external/          # 외부 API 연동
    │   └── openai_client.py # OpenAI API 클라이언트 (공유)
    ├── models/            # 데이터 모델
    │   ├── request_dto.py     # V1 Request DTO
    │   ├── response_dto.py    # V1 Response DTO
    │   ├── request_dto_v2.py  # V2 Request DTO 🆕
    │   └── response_dto_v2.py # V2 Response DTO 🆕
    ├── config/           # 설정 관리
    │   └── config.py     # 환경 변수 및 설정
    ├── utils/            # 유틸리티
    │   ├── cost_calculator.py # 비용 계산
    │   └── error_handler.py # 오류 처리
    └── exceptions/       # 커스텀 예외
        └── chat_exceptions.py # 채팅 관련 예외
```

## 아키텍처 개요

### 요청 처리 흐름
1. **API 계층** (`routes.py`): HTTP 요청 수신 및 유효성 검사
2. **서비스 계층** (`chat_service.py`): 비즈니스 로직 처리
3. **외부 API** (`openai_client.py`): OpenAI API 호출
4. **응답 생성**: 비용 계산 및 성능 메트릭 포함

### 핵심 컴포넌트

**ChatService** (`src/services/chat_service.py:19`)
- 채팅 요청의 핵심 비즈니스 로직 처리
- API 키 선택 및 검증
- 비용 계산 및 토큰 사용량 추적

**OpenAIClient** (`src/external/openai_client.py:10`)
- OpenAI Responses API 활용
- 스트리밍, 백그라운드 처리 지원
- 웹 검색 통합 기능

**API 키 관리 로직** (`src/services/chat_service.py:36`)
- `use_user_api_key=True`: 사용자 제공 키 우선 사용
- `use_user_api_key=False`: 서버 관리 키 사용
- 비용 추적은 서버 키 사용 시에만 적용

## 테스트

```bash
# V1 전체 테스트 실행
python run_tests.py

# V1 단위 테스트만 실행
python -m unittest tests.test_unit

# V1 시나리오 테스트만 실행
python -m unittest tests.test_scenarios

# V2 엔드포인트 테스트 실행 🆕
python tests/test_v2_endpoints.py
```

## 배포

```bash
# Docker로 배포
docker-compose up -d

# 로그 확인
docker-compose logs -f

# 상태 확인
curl http://localhost:8080/api/v1/system/status
```

## 환경 변수

```env
# 서버 설정
SERVER_PORT=8080

# OpenAI API
OPENAI_API_KEY=your_api_key_here

# 로깅
LOG_LEVEL=INFO
```
