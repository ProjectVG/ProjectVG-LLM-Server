from pydantic import BaseModel, Field
from typing import List, Optional
from ..request_dto import History


class ConversationSummaryRequest(BaseModel):
    """대화 흐름 요약 요청 DTO"""
    request_id: Optional[str] = Field(default="", description="요청 ID")

    # 요약할 데이터
    conversation_history: List[History] = Field(description="요약할 대화 기록")

    # 요약 옵션
    summary_length: Optional[str] = Field(
        default="medium",
        description="요약 길이 (short: 1-2문장, medium: 3-5문장, long: 상세 요약)"
    )
    include_topics: Optional[bool] = Field(default=True, description="주요 토픽 추출 여부")
    include_emotion_flow: Optional[bool] = Field(default=True, description="감정 흐름 분석 여부")
    focus_on_recent: Optional[int] = Field(default=0, description="최근 N턴에 집중 (0이면 전체)")

    # 생성 파라미터
    max_tokens: Optional[int] = Field(default=500, description="최대 토큰 수")
    model: Optional[str] = Field(default="gpt-4o-mini", description="사용할 OpenAI 모델")
    temperature: Optional[float] = Field(default=0.5, ge=0.0, le=2.0, description="요약은 중간 temperature 권장")

    # API Key 관련
    openai_api_key: Optional[str] = Field(default="", description="사용자 제공 API Key")
    use_user_api_key: Optional[bool] = Field(default=False, description="사용자 API Key 사용 여부")
