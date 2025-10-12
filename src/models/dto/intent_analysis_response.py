from pydantic import BaseModel, Field
from typing import Optional, List, Dict
import time


class IntentAnalysisResponse(BaseModel):
    """사용자 대화 의도 분석 응답 DTO"""
    # 기본 정보
    id: str = Field(description="OpenAI Response ID")
    request_id: str = Field(description="요청 ID")
    created_at: int = Field(default_factory=lambda: int(time.time()), description="생성 시간 (Unix timestamp)")
    status: str = Field(default="completed", description="응답 상태")
    model: str = Field(default="gpt-4o-mini", description="사용된 모델")

    # 의도 분석 결과
    primary_intent: str = Field(description="주요 의도 (질문, 요청, 감정표현, 일상대화 등)")
    intent_confidence: float = Field(ge=0.0, le=1.0, description="의도 신뢰도 (0.0 ~ 1.0)")
    secondary_intents: Optional[List[str]] = Field(default_factory=list, description="부가적인 의도들")

    # 엔티티 추출 결과
    extracted_entities: Optional[Dict[str, List[str]]] = Field(
        default_factory=dict,
        description="추출된 엔티티 {'인물': [...], '장소': [...], '시간': [...]}"
    )

    # 분석 상세 정보
    analysis_summary: Optional[str] = Field(default=None, description="의도 분석 요약")
    sentiment: Optional[str] = Field(default=None, description="감정 (긍정, 부정, 중립)")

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
                "primary_intent": "질문",
                "intent_confidence": 0.95,
                "secondary_intents": ["정보요청"],
                "extracted_entities": {
                    "인물": ["엄마", "동생"],
                    "장소": ["서울", "강남역"],
                    "시간": ["오늘", "3시"]
                },
                "analysis_summary": "사용자는 특정 장소에서의 만남에 대해 질문하고 있습니다.",
                "sentiment": "중립",
                "input_tokens": 80,
                "output_tokens": 120,
                "total_tokens": 200,
                "cost": 30,
                "response_time": 0.8,
                "success": True,
                "error": None,
                "use_user_api_key": False
            }
        }
