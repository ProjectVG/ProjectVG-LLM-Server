from pydantic import BaseModel, Field
from typing import List, Optional
from ..request_dto import History


class IntentAnalysisRequest(BaseModel):
    """사용자 대화 의도 분석 요청 DTO"""
    request_id: Optional[str] = Field(default="", description="요청 ID")

    # 분석할 데이터
    user_prompt: str = Field(description="분석할 사용자 메시지")
    conversation_context: Optional[List[History]] = Field(default_factory=list, description="대화 컨텍스트 (최근 3~5턴)")

    # 분석 옵션
    intent_categories: Optional[List[str]] = Field(
        default_factory=lambda: [
            "질문", "요청", "감정표현", "일상대화", "정보제공", "기타"
        ],
        description="의도 카테고리 목록 (커스터마이징 가능)"
    )
    extract_entities: Optional[bool] = Field(default=True, description="엔티티 추출 여부 (인물, 장소, 시간 등)")

    # 생성 파라미터
    model: Optional[str] = Field(default="gpt-4o-mini", description="사용할 OpenAI 모델")
    temperature: Optional[float] = Field(default=0.3, ge=0.0, le=2.0, description="의도 분석은 낮은 temperature 권장")

    # API Key 관련
    openai_api_key: Optional[str] = Field(default="", description="사용자 제공 API Key")
    use_user_api_key: Optional[bool] = Field(default=False, description="사용자 API Key 사용 여부")
