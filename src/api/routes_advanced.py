from fastapi import APIRouter
from src.models.request_dto import ChatRequest
from src.models.response_dto import ChatResponse
from src.models.dto import (
    RoleplayRequest,
    RoleplayResponse,
    IntentAnalysisRequest,
    IntentAnalysisResponse,
    ConversationSummaryRequest,
    ConversationSummaryResponse
)
from src.services.chat_service import ChatService
from src.services.roleplay_service import RoleplayService
from src.services.intent_analysis_service import IntentAnalysisService
from src.services.summary_service import ConversationSummaryService
from src.utils.logger import get_logger

logger = get_logger(__name__)

router_advanced = APIRouter(prefix="/llm/v2", tags=["LLM Advanced"])

# 서비스 인스턴스 생성
chat_service = ChatService()
roleplay_service = RoleplayService()
intent_analysis_service = IntentAnalysisService()
summary_service = ConversationSummaryService()


@router_advanced.get("/")
async def root_advanced():
    """Advanced LLM API 루트 엔드포인트"""
    logger.info("Advanced LLM API 루트 엔드포인트 접근")
    return {
        "message": "LLM Server Advanced API",
        "version": "2.0.0",
        "status": "running",
        "endpoints": [
            "/llm/v2/chat - 범용 채팅",
            "/llm/v2/roleplay - 캐릭터 롤플레잉 채팅",
            "/llm/v2/intent-analysis - 사용자 대화 의도 분석",
            "/llm/v2/conversation-summary - 대화 흐름 요약"
        ]
    }


@router_advanced.post("/chat", response_model=ChatResponse)
async def chat_advanced(request: ChatRequest):
    """
    범용 AI 채팅 엔드포인트

    Args:
        request: 채팅 요청 데이터

    Returns:
        ChatResponse: AI 응답 데이터
    """
    logger.info(f"Advanced 채팅 요청 받음: {request.user_prompt[:50]}...")

    response = chat_service.process_chat_request(request)

    logger.info(f"Advanced 채팅 응답 완료: {response.response_time:.2f}s")
    return response


@router_advanced.post("/roleplay", response_model=RoleplayResponse)
async def roleplay_chat(request: RoleplayRequest):
    """
    캐릭터 롤플레잉 채팅 엔드포인트

    캐릭터 페르소나를 기반으로 몰입감 있는 대화를 생성합니다.
    감정 상태와 행동 묘사가 포함된 응답을 반환합니다.

    Args:
        request: 롤플레잉 요청 데이터
            - character_name: 캐릭터 이름
            - character_persona: 캐릭터 성격/말투/배경
            - character_emotion: 현재 감정 상태
            - user_prompt: 사용자 메시지
            - conversation_history: 대화 기록
            - memory_context: 과거 기억

    Returns:
        RoleplayResponse: 롤플레잉 응답 데이터
            - character_response: 캐릭터의 응답
            - character_emotion: AI가 분석한 캐릭터 감정
            - character_action: 캐릭터의 행동 묘사
    """
    logger.info(f"롤플레잉 요청 받음: {request.character_name} - {request.user_prompt[:50]}...")

    response = roleplay_service.process_roleplay_request(request)

    logger.info(f"롤플레잉 응답 완료: {response.response_time:.2f}s (감정: {response.character_emotion})")
    return response


@router_advanced.post("/intent-analysis", response_model=IntentAnalysisResponse)
async def analyze_intent(request: IntentAnalysisRequest):
    """
    사용자 대화 의도 분석 엔드포인트

    사용자의 메시지에서 의도, 감정, 엔티티를 추출합니다.
    대화 맥락을 고려한 정교한 의도 분류를 제공합니다.

    Args:
        request: 의도 분석 요청 데이터
            - user_prompt: 분석할 사용자 메시지
            - conversation_context: 대화 컨텍스트 (최근 3~5턴)
            - intent_categories: 의도 카테고리 목록 (커스터마이징 가능)
            - extract_entities: 엔티티 추출 여부

    Returns:
        IntentAnalysisResponse: 의도 분석 응답 데이터
            - primary_intent: 주요 의도
            - intent_confidence: 의도 신뢰도 (0.0 ~ 1.0)
            - secondary_intents: 부가 의도들
            - extracted_entities: 추출된 엔티티 (인물, 장소, 시간 등)
            - sentiment: 감정 (긍정/부정/중립)
    """
    logger.info(f"의도 분석 요청 받음: {request.user_prompt[:50]}...")

    response = intent_analysis_service.process_intent_analysis_request(request)

    logger.info(f"의도 분석 응답 완료: {response.response_time:.2f}s (의도: {response.primary_intent}, 신뢰도: {response.intent_confidence:.2f})")
    return response


@router_advanced.post("/conversation-summary", response_model=ConversationSummaryResponse)
async def summarize_conversation(request: ConversationSummaryRequest):
    """
    대화 흐름 요약 엔드포인트

    여러 턴의 대화를 요약하고 주요 토픽과 감정 흐름을 분석합니다.
    긴 대화 기록을 효율적으로 관리할 수 있습니다.

    Args:
        request: 대화 요약 요청 데이터
            - conversation_history: 요약할 대화 기록
            - summary_length: 요약 길이 (short/medium/long)
            - include_topics: 주요 토픽 추출 여부
            - include_emotion_flow: 감정 흐름 분석 여부
            - focus_on_recent: 최근 N턴에 집중 (0이면 전체)

    Returns:
        ConversationSummaryResponse: 대화 요약 응답 데이터
            - summary_text: 대화 요약 텍스트
            - main_topics: 주요 토픽 목록
            - emotion_flow: 감정 흐름 분석
            - conversation_stats: 대화 통계
    """
    logger.info(f"대화 요약 요청 받음: {len(request.conversation_history)}턴")

    response = summary_service.process_summary_request(request)

    logger.info(f"대화 요약 응답 완료: {response.response_time:.2f}s")
    return response


@router_advanced.get("/health")
async def health_check_v2():
    """V2 API 헬스 체크 엔드포인트"""
    logger.debug("Advanced API 헬스 체크 요청")
    return {
        "status": "healthy",
        "version": "2.0.0",
        "services": {
            "chat": "operational",
            "roleplay": "operational",
            "intent_analysis": "operational",
            "conversation_summary": "operational"
        }
    }
