from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
import time


class ConversationSummaryResponse(BaseModel):
    """대화 흐름 요약 응답 DTO"""
    # 기본 정보
    id: str = Field(description="OpenAI Response ID")
    request_id: str = Field(description="요청 ID")
    created_at: int = Field(default_factory=lambda: int(time.time()), description="생성 시간 (Unix timestamp)")
    status: str = Field(default="completed", description="응답 상태")
    model: str = Field(default="gpt-4o-mini", description="사용된 모델")

    # 요약 결과
    summary_text: str = Field(description="대화 요약 텍스트")
    summary_length: str = Field(default="medium", description="요약 길이 (short/medium/long)")

    # 주요 토픽
    main_topics: Optional[List[str]] = Field(default_factory=list, description="주요 토픽 목록")

    # 감정 흐름 분석
    emotion_flow: Optional[List[Dict[str, Any]]] = Field(
        default_factory=list,
        description="감정 흐름 [{'turn': 1, 'emotion': '기쁨', 'intensity': 0.8}, ...]"
    )

    # 대화 통계
    conversation_stats: Optional[Dict[str, Any]] = Field(
        default_factory=dict,
        description="대화 통계 {'total_turns': 10, 'user_turns': 5, 'ai_turns': 5}"
    )

    # 토큰 사용량
    input_tokens: int = Field(default=0, ge=0, description="입력 토큰 수")
    output_tokens: int = Field(default=0, ge=0, description="출력 토큰 수")
    total_tokens: int = Field(default=0, ge=0, description="총 토큰 수")

    # 비용 및 성능
    cost: Optional[int] = Field(default=None, ge=0, description="계산된 비용 (밀리센트)")
    response_time: Optional[float] = Field(default=None, ge=0.0, description="응답 시간 (초)")

    # 상태 정보
    success: bool = Field(default=True, description="성공 여부")
    error: Optional[str] = Field(default=None, description="에러 메시지")
    use_user_api_key: bool = Field(default=False, description="사용자 API Key 사용 여부")

    class Config:
        json_schema_extra = {
            "example": {
                "id": "resp_12345",
                "request_id": "req_67890",
                "created_at": 1641234567,
                "status": "completed",
                "model": "gpt-4o-mini",
                "summary_text": "사용자와 AI가 오늘 날씨와 주말 계획에 대해 대화했습니다. 사용자는 영화 관람을 계획 중이며, AI는 추천 영화를 제안했습니다.",
                "summary_length": "medium",
                "main_topics": ["날씨", "주말 계획", "영화"],
                "emotion_flow": [
                    {"turn": 1, "emotion": "중립", "intensity": 0.5},
                    {"turn": 3, "emotion": "기쁨", "intensity": 0.7},
                    {"turn": 5, "emotion": "흥미", "intensity": 0.8}
                ],
                "conversation_stats": {
                    "total_turns": 10,
                    "user_turns": 5,
                    "ai_turns": 5,
                    "avg_user_message_length": 25,
                    "avg_ai_message_length": 40
                },
                "input_tokens": 500,
                "output_tokens": 150,
                "total_tokens": 650,
                "cost": 80,
                "response_time": 2.1,
                "success": True,
                "error": None,
                "use_user_api_key": False
            }
        }
