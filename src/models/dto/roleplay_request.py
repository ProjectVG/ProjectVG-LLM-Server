from pydantic import BaseModel, Field
from typing import List, Optional
from ..request_dto import History


class RoleplayRequest(BaseModel):
    """캐릭터 롤플레잉 채팅 요청 DTO"""
    request_id: Optional[str] = Field(default="", description="요청 ID")

    # 캐릭터 정보
    character_name: str = Field(description="캐릭터 이름")
    character_persona: str = Field(description="캐릭터 페르소나 (성격, 말투, 배경 등)")
    character_emotion: Optional[str] = Field(default="중립", description="현재 캐릭터 감정 상태")

    # 사용자 입력
    user_prompt: str = Field(description="사용자 메시지")

    # 대화 맥락
    conversation_history: Optional[List[History]] = Field(default_factory=list, description="대화 기록")
    memory_context: Optional[str] = Field(default="", description="메모리 컨텍스트 (과거 기억)")

    # 생성 파라미터
    max_tokens: Optional[int] = Field(default=1000, description="최대 토큰 수")
    temperature: Optional[float] = Field(default=0.8, ge=0.0, le=2.0, description="응답 다양성 (롤플레잉은 기본 0.8)")
    model: Optional[str] = Field(default="gpt-4o-mini", description="사용할 OpenAI 모델")

    # API Key 관련
    openai_api_key: Optional[str] = Field(default="", description="사용자 제공 API Key")
    use_user_api_key: Optional[bool] = Field(default=False, description="사용자 API Key 사용 여부")
