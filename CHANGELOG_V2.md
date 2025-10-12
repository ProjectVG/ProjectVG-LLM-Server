# LLM Server V2 변경 사항

## 버전 2.0.0 (2025-10-08)

### ✨ 새로운 기능

#### 1. V2 API 엔드포인트 추가
- **엔드포인트 프리픽스**: `/llm/v2`
- **호환성**: V1 API와 병렬 운영 가능

#### 2. 캐릭터 롤플레잉 API (`/llm/v2/roleplay`)
- **기능**: 캐릭터 페르소나 기반 몰입감 있는 대화 생성
- **입력**:
  - 캐릭터 이름, 페르소나, 감정 상태
  - 대화 기록 및 메모리 컨텍스트
- **출력**:
  - 캐릭터 응답 텍스트
  - AI가 분석한 감정
  - 행동 묘사 (선택사항)
- **특징**:
  - JSON 형식의 구조화된 응답
  - 페르소나 기반 말투 및 성격 반영
  - 감정 변화 추적

#### 3. 사용자 대화 의도 분석 API (`/llm/v2/intent-analysis`)
- **기능**: 사용자 메시지에서 의도와 엔티티 추출
- **입력**:
  - 분석할 사용자 메시지
  - 대화 컨텍스트 (선택사항)
  - 커스터마이징 가능한 의도 카테고리
- **출력**:
  - 주요 의도 및 신뢰도 (0.0 ~ 1.0)
  - 부가 의도 목록
  - 추출된 엔티티 (인물, 장소, 시간 등)
  - 전체 감정 (긍정/부정/중립)
- **특징**:
  - NLU(자연어 이해) 엔진
  - 의도 카테고리 커스터마이징
  - 멀티 엔티티 추출

#### 4. 대화 흐름 요약 API (`/llm/v2/conversation-summary`)
- **기능**: 여러 턴의 대화를 요약하고 분석
- **입력**:
  - 요약할 대화 기록
  - 요약 길이 (short/medium/long)
  - 토픽 추출 여부
  - 감정 흐름 분석 여부
- **출력**:
  - 대화 요약 텍스트
  - 주요 토픽 목록
  - 턴별 감정 흐름
  - 대화 통계 (총 턴 수, 평균 메시지 길이 등)
- **특징**:
  - 긴 대화 압축
  - 주요 토픽 자동 추출
  - 감정 변화 추적

### 🏗️ 아키텍처 변경

#### 새로운 파일 구조
```
src/
├── api/
│   └── routes_v2.py                  # V2 API 라우터 (신규)
├── models/
│   ├── request_dto_v2.py             # V2 Request DTO (신규)
│   └── response_dto_v2.py            # V2 Response DTO (신규)
└── services/
    ├── roleplay_service.py           # 롤플레잉 서비스 (신규)
    ├── intent_analysis_service.py    # 의도 분석 서비스 (신규)
    └── summary_service.py            # 대화 요약 서비스 (신규)
```

#### 독립적인 서비스 아키텍처
- 각 V2 엔드포인트마다 전용 서비스 클래스 구현
- `OpenAIClient`만 공유하여 API 호출 통일성 유지
- 서비스별 특화된 시스템 프롬프트 및 응답 파싱

### 📚 문서화

#### 새로운 문서
- **`docs/API_V2_GUIDE.md`**: V2 API 상세 가이드
  - 각 엔드포인트 명세
  - 요청/응답 예시
  - 사용 케이스
  - Python 클라이언트 예시

- **`CHANGELOG_V2.md`**: V2 변경 사항 (본 문서)

#### 업데이트된 문서
- **`README.md`**: V2 API 소개 및 사용법 추가
- **`CLAUDE.md`**: V2 개발 가이드 추가

### 🧪 테스트

#### 새로운 테스트 파일
- **`tests/test_v2_endpoints.py`**: V2 엔드포인트 통합 테스트
  - 롤플레잉 API 테스트
  - 의도 분석 API 테스트
  - 대화 요약 API 테스트
  - 검증 에러 처리 테스트
  - 헬스 체크 테스트

### 🔧 기술 세부사항

#### Request DTO (V2)
- **`RoleplayRequest`**:
  - character_name, character_persona, character_emotion
  - conversation_history, memory_context
  - 기본 temperature=0.8 (롤플레잉 특화)

- **`IntentAnalysisRequest`**:
  - intent_categories (커스터마이징 가능)
  - extract_entities 옵션
  - 기본 temperature=0.3 (정확도 우선)

- **`ConversationSummaryRequest`**:
  - summary_length (short/medium/long)
  - include_topics, include_emotion_flow 옵션
  - focus_on_recent (최근 N턴 집중)

#### Response DTO (V2)
- **`RoleplayResponse`**:
  - character_response, character_emotion, character_action
  - 토큰 사용량 및 비용 정보

- **`IntentAnalysisResponse`**:
  - primary_intent, intent_confidence
  - secondary_intents, extracted_entities
  - sentiment 분석

- **`ConversationSummaryResponse`**:
  - summary_text, main_topics
  - emotion_flow, conversation_stats

#### 비용 계산
- V1과 동일한 비용 계산 로직 사용
- 서버 API Key 사용 시에만 비용 계산
- 사용자 API Key 사용 시 비용 0 (토큰 수도 0)

### ⚙️ 설정 및 호환성

#### 환경 변수
- V1과 동일한 환경 변수 사용
- 추가 환경 변수 없음

#### CORS 설정
- V1과 동일한 CORS 미들웨어 공유

#### 에러 처리
- V1과 동일한 예외 핸들러 사용
- 모든 V2 서비스는 동일한 예외 체계 따름

### 📈 성능 및 최적화

#### 응답 시간
- 모든 V2 엔드포인트에서 `response_time` 측정
- perf_counter 사용한 고정밀도 시간 측정

#### 프롬프트 최적화
- 각 엔드포인트별 특화된 시스템 프롬프트
- JSON 형식 응답으로 구조화된 데이터 추출

#### 토큰 효율성
- 의도 분석: max_tokens=500 (짧은 응답)
- 대화 요약: max_tokens=500 (중간 길이)
- 롤플레잉: max_tokens=200 (자연스러운 대화)

### 🚀 배포 및 운영

#### Docker 지원
- 기존 docker-compose.yml과 호환
- 별도 설정 없이 V2 API 자동 포함

#### API 문서
- FastAPI 자동 문서 생성 (Swagger UI)
- `/docs` 엔드포인트에서 V1 + V2 통합 문서 확인

#### 모니터링
- V2 API 전용 헬스 체크: `GET /llm/v2/health`
- 각 서비스별 상태 확인

### 🔄 마이그레이션 가이드

#### V1에서 V2로 전환
1. **엔드포인트 경로 변경**: `/api/v1` → `/llm/v2`
2. **기능별 엔드포인트 선택**:
   - 일반 채팅 → `/llm/v2/chat`
   - 캐릭터 대화 → `/llm/v2/roleplay`
   - 의도 파악 → `/llm/v2/intent-analysis`
   - 대화 요약 → `/llm/v2/conversation-summary`
3. **Request Body 구조 확인**: 각 엔드포인트별 필수 필드 확인
4. **Response 구조 변경**: 각 엔드포인트별 특화된 응답 필드

#### 병렬 운영
- V1과 V2는 동시 운영 가능
- 기존 V1 API는 변경 없이 계속 사용 가능
- 필요에 따라 V2의 특화 엔드포인트만 선택적으로 활용

### 📋 향후 계획

#### 계획된 기능 (V2.1)
- [ ] 스트리밍 응답 지원 (롤플레잉)
- [ ] 멀티턴 대화 관리 (자동 요약)
- [ ] 캐릭터 감정 히스토리 추적
- [ ] 의도 분석 커스텀 카테고리 학습

#### 성능 개선 (V2.2)
- [ ] 응답 캐싱 (동일 요청 빠른 응답)
- [ ] 배치 처리 (여러 요청 동시 처리)
- [ ] 프롬프트 최적화 (토큰 사용량 절감)

---

**문서 버전**: 2.0.0
**작성일**: 2025-10-08
**작성자**: LLM Server Development Team
