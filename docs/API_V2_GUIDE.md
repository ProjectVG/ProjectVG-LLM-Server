# LLM Server API V2 가이드

## 개요

LLM Server API V2는 기존 V1 API의 범용 채팅 기능을 확장하여, 특화된 3가지 새로운 엔드포인트를 제공합니다.

### 주요 변경사항

- **엔드포인트 프리픽스**: `/api/v1` → `/llm/v2`
- **새로운 엔드포인트**: 롤플레잉, 의도 분석, 대화 요약
- **독립적인 서비스 아키텍처**: 각 엔드포인트마다 전용 서비스 클래스

---

## 엔드포인트 목록

### 1. 범용 채팅 (V1과 동일)
- **경로**: `POST /llm/v2/chat`
- **설명**: 일반적인 AI 채팅 기능 (V1과 동일한 동작)
- **용도**: 기본 대화, 질의응답

### 2. 캐릭터 롤플레잉
- **경로**: `POST /llm/v2/roleplay`
- **설명**: 캐릭터 페르소나 기반 롤플레잉 채팅
- **용도**: 게임 NPC, 가상 캐릭터와의 대화

### 3. 사용자 대화 의도 분석
- **경로**: `POST /llm/v2/intent-analysis`
- **설명**: 사용자 메시지의 의도와 엔티티 추출
- **용도**: 챗봇 의도 파악, NLU(자연어 이해)

### 4. 대화 흐름 요약
- **경로**: `POST /llm/v2/conversation-summary`
- **설명**: 여러 턴의 대화를 요약하고 주요 토픽 추출
- **용도**: 대화 기록 관리, 컨텍스트 압축

---

## 상세 API 명세

## 1️⃣ 캐릭터 롤플레잉 API

### 엔드포인트
```
POST /llm/v2/roleplay
```

### Request Body
```json
{
  "request_id": "req_001",
  "character_name": "루나",
  "character_persona": "밝고 쾌활한 고양이 소녀. 귀여운 말투를 사용하며 '냥'을 자주 붙인다.",
  "character_emotion": "기쁨",
  "user_prompt": "안녕! 오늘 뭐 하고 있어?",
  "conversation_history": [
    {"role": "user", "content": "이전 대화 내용"},
    {"role": "assistant", "content": "이전 AI 응답"}
  ],
  "memory_context": "루나는 주인을 매우 좋아하며 함께 있는 것을 좋아한다.",
  "temperature": 0.8,
  "max_tokens": 200,
  "model": "gpt-4o-mini"
}
```

### Response
```json
{
  "id": "resp_12345",
  "request_id": "req_001",
  "created_at": 1641234567,
  "status": "completed",
  "model": "gpt-4o-mini",
  "character_response": "안녕하냥~! 지금 막 낮잠에서 깼어냥! 너를 보니까 너무 기뻐냥!",
  "character_emotion": "기쁨",
  "character_action": "*밝게 웃으며 손을 흔든다*",
  "input_tokens": 150,
  "output_tokens": 80,
  "total_tokens": 230,
  "cached_tokens": 0,
  "cost": 45,
  "response_time": 1.5,
  "success": true,
  "error": null,
  "use_user_api_key": false
}
```

### 주요 필드 설명
- **character_name**: 캐릭터 이름 (필수)
- **character_persona**: 캐릭터 성격, 말투, 배경 등 (필수)
- **character_emotion**: 현재 감정 상태 (기쁨, 슬픔, 화남, 놀람, 중립 등)
- **memory_context**: 과거 기억 또는 배경 정보
- **character_response**: AI가 생성한 캐릭터의 응답
- **character_action**: AI가 추론한 캐릭터의 행동 묘사

---

## 2️⃣ 사용자 대화 의도 분석 API

### 엔드포인트
```
POST /llm/v2/intent-analysis
```

### Request Body
```json
{
  "request_id": "req_002",
  "user_prompt": "오늘 강남역에서 엄마랑 3시에 만나기로 했는데 어디서 만나기로 했더라?",
  "conversation_context": [
    {"role": "user", "content": "최근 대화 컨텍스트"},
    {"role": "assistant", "content": "AI 응답"}
  ],
  "intent_categories": ["질문", "요청", "감정표현", "일상대화", "정보제공", "기타"],
  "extract_entities": true,
  "temperature": 0.3,
  "model": "gpt-4o-mini"
}
```

### Response
```json
{
  "id": "resp_12345",
  "request_id": "req_002",
  "created_at": 1641234567,
  "status": "completed",
  "model": "gpt-4o-mini",
  "primary_intent": "질문",
  "intent_confidence": 0.95,
  "secondary_intents": ["정보요청"],
  "extracted_entities": {
    "인물": ["엄마"],
    "장소": ["강남역"],
    "시간": ["오늘", "3시"]
  },
  "analysis_summary": "사용자는 특정 장소에서의 만남 약속을 기억하지 못해 질문하고 있습니다.",
  "sentiment": "중립",
  "input_tokens": 80,
  "output_tokens": 120,
  "total_tokens": 200,
  "cost": 30,
  "response_time": 0.8,
  "success": true,
  "error": null,
  "use_user_api_key": false
}
```

### 주요 필드 설명
- **intent_categories**: 분류할 의도 카테고리 목록 (커스터마이징 가능)
- **extract_entities**: 엔티티 추출 여부 (인물, 장소, 시간 등)
- **primary_intent**: 주요 의도 (카테고리 중 하나)
- **intent_confidence**: 의도 분류 신뢰도 (0.0 ~ 1.0)
- **extracted_entities**: 추출된 엔티티 맵
- **sentiment**: 전체적인 감정 (긍정/부정/중립)

---

## 3️⃣ 대화 흐름 요약 API

### 엔드포인트
```
POST /llm/v2/conversation-summary
```

### Request Body
```json
{
  "request_id": "req_003",
  "conversation_history": [
    {"role": "user", "content": "오늘 날씨가 어때?"},
    {"role": "assistant", "content": "오늘은 맑고 화창한 날씨입니다."},
    {"role": "user", "content": "그럼 주말에 뭐 할까?"},
    {"role": "assistant", "content": "날씨가 좋으니 야외 활동을 추천드립니다."},
    {"role": "user", "content": "좋아! 그럼 영화는 어때?"},
    {"role": "assistant", "content": "영화 관람도 좋은 선택입니다."}
  ],
  "summary_length": "medium",
  "include_topics": true,
  "include_emotion_flow": true,
  "focus_on_recent": 0,
  "temperature": 0.5,
  "max_tokens": 500,
  "model": "gpt-4o-mini"
}
```

### Response
```json
{
  "id": "resp_12345",
  "request_id": "req_003",
  "created_at": 1641234567,
  "status": "completed",
  "model": "gpt-4o-mini",
  "summary_text": "사용자와 AI가 오늘 날씨와 주말 계획에 대해 대화했습니다. 사용자는 영화 관람을 계획 중이며, AI는 야외 활동과 영화를 추천했습니다.",
  "summary_length": "medium",
  "main_topics": ["날씨", "주말 계획", "영화"],
  "emotion_flow": [
    {"turn": 1, "emotion": "중립", "intensity": 0.5},
    {"turn": 3, "emotion": "기쁨", "intensity": 0.7},
    {"turn": 5, "emotion": "흥미", "intensity": 0.8}
  ],
  "conversation_stats": {
    "total_turns": 6,
    "user_turns": 3,
    "ai_turns": 3,
    "avg_user_message_length": 20,
    "avg_ai_message_length": 35
  },
  "input_tokens": 500,
  "output_tokens": 150,
  "total_tokens": 650,
  "cost": 80,
  "response_time": 2.1,
  "success": true,
  "error": null,
  "use_user_api_key": false
}
```

### 주요 필드 설명
- **summary_length**: 요약 길이 (short/medium/long)
- **include_topics**: 주요 토픽 추출 여부
- **include_emotion_flow**: 감정 흐름 분석 여부
- **focus_on_recent**: 최근 N턴에 집중 (0이면 전체)
- **main_topics**: 대화에서 다룬 주요 토픽 목록
- **emotion_flow**: 턴별 감정 흐름 분석
- **conversation_stats**: 대화 통계 (총 턴 수, 평균 메시지 길이 등)

---

## 헬스 체크 및 정보 엔드포인트

### V2 루트
```
GET /llm/v2/
```
**응답**: V2 API 정보 및 사용 가능한 엔드포인트 목록

### 헬스 체크
```
GET /llm/v2/health
```
**응답**: V2 API 및 각 서비스의 상태 정보

---

## 공통 사항

### API Key 관리
모든 V2 엔드포인트는 V1과 동일한 API Key 관리 방식을 사용합니다:
- **서버 API Key**: 기본적으로 서버의 OpenAI API Key 사용
- **사용자 API Key**: `use_user_api_key: true` 설정 시 사용자 제공 키 사용
- **비용 계산**: 서버 API Key 사용 시에만 비용 계산 (밀리센트 단위)

### 에러 처리
모든 V2 엔드포인트는 동일한 에러 응답 형식을 사용합니다:
```json
{
  "success": false,
  "error": "에러 메시지",
  "error_code": "ERROR_CODE",
  "details": {}
}
```

### 성능 측정
모든 응답에 `response_time` 필드가 포함되어 처리 시간을 확인할 수 있습니다.

---

## 사용 예시

### Python 클라이언트 예시

```python
import requests

BASE_URL = "http://localhost:8080"

# 1. 캐릭터 롤플레잉
roleplay_data = {
    "character_name": "루나",
    "character_persona": "밝고 쾌활한 고양이 소녀",
    "character_emotion": "기쁨",
    "user_prompt": "안녕!"
}
response = requests.post(f"{BASE_URL}/llm/v2/roleplay", json=roleplay_data)
print(response.json()["character_response"])

# 2. 의도 분석
intent_data = {
    "user_prompt": "강남역에서 3시에 만나자",
    "extract_entities": True
}
response = requests.post(f"{BASE_URL}/llm/v2/intent-analysis", json=intent_data)
print(response.json()["primary_intent"])

# 3. 대화 요약
summary_data = {
    "conversation_history": [
        {"role": "user", "content": "안녕"},
        {"role": "assistant", "content": "안녕하세요"}
    ],
    "summary_length": "short"
}
response = requests.post(f"{BASE_URL}/llm/v2/conversation-summary", json=summary_data)
print(response.json()["summary_text"])
```

---

## 마이그레이션 가이드 (V1 → V2)

### V1에서 V2로 전환 시 변경사항

1. **엔드포인트 경로 변경**
   - V1: `/api/v1/chat`
   - V2: `/llm/v2/chat`

2. **호환성**
   - V1과 V2는 병렬 운영 가능
   - 기존 V1 API는 계속 사용 가능
   - 필요에 따라 V2의 특화 엔드포인트 활용

3. **추천 사용 케이스**
   - 일반 채팅: `/llm/v2/chat` (V1과 동일)
   - 게임/엔터테인먼트: `/llm/v2/roleplay`
   - 챗봇 NLU: `/llm/v2/intent-analysis`
   - 대화 관리: `/llm/v2/conversation-summary`

---

## 기술 아키텍처

### 디렉토리 구조
```
src/
├── api/
│   ├── routes.py          # V1 API 라우터
│   └── routes_v2.py       # V2 API 라우터 (신규)
├── models/
│   ├── request_dto.py     # V1 Request DTO
│   ├── response_dto.py    # V1 Response DTO
│   ├── request_dto_v2.py  # V2 Request DTO (신규)
│   └── response_dto_v2.py # V2 Response DTO (신규)
├── services/
│   ├── chat_service.py             # 범용 채팅 서비스
│   ├── roleplay_service.py         # 롤플레잉 서비스 (신규)
│   ├── intent_analysis_service.py  # 의도 분석 서비스 (신규)
│   └── summary_service.py          # 대화 요약 서비스 (신규)
└── external/
    └── openai_client.py    # OpenAI API 클라이언트 (공유)
```

### 서비스 독립성
- 각 V2 엔드포인트는 독립적인 서비스 클래스를 가짐
- `OpenAIClient`만 공유하여 API 호출 통일성 유지
- 서비스별 특화된 프롬프트 및 응답 파싱 로직

---

## 참고사항

### 테스트
V2 API 테스트는 `tests/test_v2_endpoints.py` 파일에 구현되어 있습니다:
```bash
python tests/test_v2_endpoints.py
```

### FastAPI 문서
서버 실행 후 자동 생성된 API 문서 확인:
- Swagger UI: `http://localhost:8080/docs`
- ReDoc: `http://localhost:8080/redoc`

### 로깅
모든 V2 API 요청/응답은 구조화된 로그로 기록됩니다:
- 요청 ID 추적
- 응답 시간 측정
- 에러 상세 정보

---

**문서 버전**: 2.0.0
**최종 수정일**: 2025-10-08
