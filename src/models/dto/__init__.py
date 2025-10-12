"""
Advanced LLM API Data Transfer Objects (DTOs)

이 모듈은 특화된 LLM API의 요청/응답 데이터 모델을 제공합니다.
- 캐릭터 롤플레잉
- 의도 분석
- 대화 요약

사용 예시:
    from src.models.dto import (
        RoleplayRequest, RoleplayResponse,
        IntentAnalysisRequest, IntentAnalysisResponse,
        ConversationSummaryRequest, ConversationSummaryResponse
    )
"""

# Request DTOs
from .roleplay_request import RoleplayRequest
from .intent_analysis_request import IntentAnalysisRequest
from .conversation_summary_request import ConversationSummaryRequest

# Response DTOs
from .roleplay_response import RoleplayResponse
from .intent_analysis_response import IntentAnalysisResponse
from .conversation_summary_response import ConversationSummaryResponse

__all__ = [
    # Request DTOs
    "RoleplayRequest",
    "IntentAnalysisRequest",
    "ConversationSummaryRequest",

    # Response DTOs
    "RoleplayResponse",
    "IntentAnalysisResponse",
    "ConversationSummaryResponse",
]
