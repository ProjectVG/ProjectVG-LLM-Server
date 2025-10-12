from pydantic import BaseModel, Field
from typing import Optional
import time


class RoleplayResponse(BaseModel):
    """캐릭터 롤플레잉 채팅 응답 DTO"""
    # 기본 정보
    id: str = Field(description="OpenAI Response ID")
    request_id: str = Field(description="요청 ID")
    created_at: int = Field(default_factory=lambda: int(time.time()), description="생성 시간 (Unix timestamp)")
    status: str = Field(default="completed", description="응답 상태")
    model: str = Field(default="gpt-4o-mini", description="사용된 모델")

    # 롤플레잉 응답 데이터
    character_response: str = Field(description="캐릭터의 응답 텍스트")
    character_emotion: Optional[str] = Field(default=None, description="캐릭터의 현재 감정 (AI 분석)")
    character_action: Optional[str] = Field(default=None, description="캐릭터의 행동 묘사")

    # 토큰 사용량
    input_tokens: int = Field(default=0, ge=0, description="입력 토큰 수")
    output_tokens: int = Field(default=0, ge=0, description="출력 토큰 수")
    total_tokens: int = Field(default=0, ge=0, description="총 토큰 수")
    cached_tokens: int = Field(default=0, ge=0, description="캐시된 토큰 수")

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
                "character_response": "안녕! 오늘 기분이 어때? 나는 너를 만나서 정말 기뻐!",
                "character_emotion": "기쁨",
                "character_action": "*밝게 웃으며 손을 흔든다*",
                "input_tokens": 150,
                "output_tokens": 80,
                "total_tokens": 230,
                "cached_tokens": 0,
                "cost": 45,
                "response_time": 1.5,
                "success": True,
                "error": None,
                "use_user_api_key": False
            }
        }
