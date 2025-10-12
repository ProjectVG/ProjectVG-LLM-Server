"""
Intent Analysis Service

사용자 대화 의도 분석을 처리하는 서비스
"""

import time
import json
from src.services.base_service import BaseService
from src.models.dto import IntentAnalysisRequest, IntentAnalysisResponse
from src.utils.logger import get_logger
from src.exceptions.chat_exceptions import (
    ChatServiceException,
    OpenAIClientException,
    ValidationException
)

logger = get_logger(__name__)


class IntentAnalysisService(BaseService):
    """사용자 대화 의도 분석을 처리하는 서비스 클래스"""

    def _validate_request(self, request: IntentAnalysisRequest) -> None:
        """요청 데이터 검증"""
        if not request.user_prompt or request.user_prompt.strip() == "":
            raise ValidationException(
                message="user_prompt는 필수 필드입니다.",
                field="user_prompt",
                value=request.user_prompt
            )

    def _build_system_prompt(self, request: IntentAnalysisRequest) -> str:
        """의도 분석용 시스템 프롬프트 생성"""
        categories_str = ", ".join(request.intent_categories)

        prompt = f"""당신은 사용자의 대화 의도를 분석하는 전문 AI입니다.

【분석 대상】
사용자 메시지: "{request.user_prompt}"

【의도 카테고리】
{categories_str}

【분석 요구사항】
1. 사용자 메시지의 주요 의도를 파악하세요.
2. 의도에 대한 신뢰도(0.0 ~ 1.0)를 제공하세요.
3. 부가적인 의도가 있다면 함께 나열하세요.
"""

        if request.extract_entities:
            prompt += """4. 메시지에서 주요 엔티티(인물, 장소, 시간 등)를 추출하세요.
"""

        prompt += """5. 전체적인 감정(긍정/부정/중립)을 판단하세요.

【응답 형식】
응답은 반드시 아래 JSON 형식으로 작성하세요:
{
    "primary_intent": "주요 의도 (카테고리 중 하나)",
    "intent_confidence": 0.95,
    "secondary_intents": ["부가 의도1", "부가 의도2"],
    "extracted_entities": {
        "인물": ["인물1", "인물2"],
        "장소": ["장소1"],
        "시간": ["시간1"]
    },
    "analysis_summary": "의도 분석 요약 설명",
    "sentiment": "긍정/부정/중립"
}

예시:
{
    "primary_intent": "질문",
    "intent_confidence": 0.95,
    "secondary_intents": ["정보요청"],
    "extracted_entities": {
        "인물": ["엄마"],
        "장소": ["강남역"],
        "시간": ["오늘 3시"]
    },
    "analysis_summary": "사용자는 특정 장소에서의 만남 시간을 질문하고 있습니다.",
    "sentiment": "중립"
}
"""
        return prompt

    def _parse_response(self, output_text: str) -> dict:
        """LLM 응답을 파싱하여 의도 분석 데이터 추출"""
        try:
            # JSON 형식으로 파싱 시도
            parsed = json.loads(output_text)
            return {
                "primary_intent": parsed.get("primary_intent", "기타"),
                "intent_confidence": float(parsed.get("intent_confidence", 0.5)),
                "secondary_intents": parsed.get("secondary_intents", []),
                "extracted_entities": parsed.get("extracted_entities", {}),
                "analysis_summary": parsed.get("analysis_summary", None),
                "sentiment": parsed.get("sentiment", "중립")
            }
        except (json.JSONDecodeError, ValueError) as e:
            # JSON 파싱 실패 시 기본값 반환
            logger.warning(f"의도 분석 응답 JSON 파싱 실패: {e}, 기본값 사용")
            return {
                "primary_intent": "기타",
                "intent_confidence": 0.5,
                "secondary_intents": [],
                "extracted_entities": {},
                "analysis_summary": output_text[:200],  # 원본 텍스트 일부를 요약으로 사용
                "sentiment": "중립"
            }

    def process_intent_analysis_request(self, request: IntentAnalysisRequest) -> IntentAnalysisResponse:
        """
        사용자 대화 의도 분석 요청 처리

        Args:
            request: 의도 분석 요청 데이터

        Returns:
            IntentAnalysisResponse: 의도 분석 응답 데이터

        Raises:
            ChatServiceException: 처리 중 오류 발생 시
            ValidationException: 요청 데이터 검증 실패 시
        """
        try:
            logger.debug(f"의도 분석 요청 처리 시작: {request.user_prompt[:50]}...")

            # 요청 데이터 검증
            self._validate_request(request)

            # 시스템 프롬프트 생성
            system_prompt = self._build_system_prompt(request)

            # 대화 컨텍스트 변환
            conversation_context = [item.model_dump() for item in (request.conversation_context or [])]

            # 메시지 리스트 구성 (컨텍스트가 있으면 포함)
            messages = [
                {"role": "system", "content": system_prompt}
            ] + conversation_context

            # API Key 선택
            selected_api_key = self._select_api_key(request.openai_api_key, request.use_user_api_key)
            use_user_api_key = bool(request.use_user_api_key and request.openai_api_key)

            # 응답 시간 측정 시작
            start_time = time.perf_counter()

            # OpenAI API 호출
            openai_response = self.openai_client.generate_response(
                messages=messages,
                api_key=selected_api_key,
                model=request.model,
                instructions="",
                max_tokens=500,  # 의도 분석은 짧은 응답
                temperature=request.temperature
            )

            # 응답 시간 측정
            response_time = self._measure_response_time(start_time)

            # 비용 계산
            cost = self._calculate_cost(openai_response, use_user_api_key)

            # 응답 파싱
            parsed_response = self._parse_response(openai_response.output_text)

            # 토큰 사용량 추출 (IntentAnalysisResponse는 cached_tokens 필드가 없음)
            input_tokens, output_tokens, total_tokens, _ = self._extract_token_usage(
                openai_response, use_user_api_key
            )

            # IntentAnalysisResponse 생성
            response = IntentAnalysisResponse(
                id=openai_response.id,
                request_id=request.request_id,
                created_at=openai_response.created_at,
                status=openai_response.status,
                model=openai_response.model,
                primary_intent=parsed_response["primary_intent"],
                intent_confidence=parsed_response["intent_confidence"],
                secondary_intents=parsed_response["secondary_intents"],
                extracted_entities=parsed_response["extracted_entities"],
                analysis_summary=parsed_response["analysis_summary"],
                sentiment=parsed_response["sentiment"],
                input_tokens=input_tokens,
                output_tokens=output_tokens,
                total_tokens=total_tokens,
                cost=cost,
                response_time=response_time,
                success=True,
                use_user_api_key=use_user_api_key
            )

            logger.info(f"의도 분석 응답 처리 완료: {response.response_time:.2f}s (의도: {response.primary_intent}, 신뢰도: {response.intent_confidence:.2f})")
            return response

        except (ValidationException, OpenAIClientException):
            # 검증 에러와 OpenAI 에러는 그대로 재발생
            raise
        except Exception as e:
            error_msg = f"의도 분석 요청 처리 중 예상치 못한 오류: {str(e)}"
            logger.error(error_msg)
            raise ChatServiceException(
                message=error_msg,
                error_code="INTENT_ANALYSIS_PROCESSING_ERROR",
                details={"request_id": request.request_id}
            )
