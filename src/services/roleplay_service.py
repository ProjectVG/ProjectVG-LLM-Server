"""
Roleplay Service

캐릭터 롤플레잉 채팅을 처리하는 서비스
"""

import time
import json
from src.services.base_service import BaseService
from src.models.dto import RoleplayRequest, RoleplayResponse
from src.utils.logger import get_logger
from src.exceptions.chat_exceptions import (
    ChatServiceException,
    OpenAIClientException,
    ValidationException
)

logger = get_logger(__name__)


class RoleplayService(BaseService):
    """캐릭터 롤플레잉 채팅을 처리하는 서비스 클래스"""

    def _validate_request(self, request: RoleplayRequest) -> None:
        """요청 데이터 검증"""
        if not request.character_name or request.character_name.strip() == "":
            raise ValidationException(
                message="character_name은 필수 필드입니다.",
                field="character_name",
                value=request.character_name
            )

        if not request.character_persona or request.character_persona.strip() == "":
            raise ValidationException(
                message="character_persona는 필수 필드입니다.",
                field="character_persona",
                value=request.character_persona
            )

        if not request.user_prompt or request.user_prompt.strip() == "":
            raise ValidationException(
                message="user_prompt는 필수 필드입니다.",
                field="user_prompt",
                value=request.user_prompt
            )

    def _build_system_prompt(self, request: RoleplayRequest) -> str:
        """롤플레잉용 시스템 프롬프트 생성"""
        prompt = f"""당신은 '{request.character_name}'라는 캐릭터로 롤플레잉을 합니다.

【캐릭터 페르소나】
{request.character_persona}

【현재 감정 상태】
{request.character_emotion}

【과거 기억 (메모리 컨텍스트)】
{request.memory_context if request.memory_context else "없음"}

【롤플레잉 규칙】
1. 항상 '{request.character_name}'의 입장에서 대화하세요.
2. 페르소나에 맞는 말투와 성격을 유지하세요.
3. 현재 감정 상태를 반영하여 응답하세요.
4. 필요 시 캐릭터의 행동이나 표정을 묘사하세요 (예: *웃으며*, *고개를 갸우뚱하며*).
5. 자연스럽고 몰입감 있는 대화를 이어가세요.

【응답 형식】
응답은 반드시 아래 JSON 형식으로 작성하세요:
{{
    "response": "캐릭터의 대사",
    "emotion": "현재 감정 (기쁨/슬픔/화남/놀람/중립 등)",
    "action": "행동 묘사 (선택사항, 없으면 null)"
}}

예시:
{{
    "response": "안녕! 오늘 기분이 어때? 나는 너를 만나서 정말 기뻐!",
    "emotion": "기쁨",
    "action": "*밝게 웃으며 손을 흔든다*"
}}
"""
        return prompt

    def _parse_response(self, output_text: str) -> dict:
        """LLM 응답을 파싱하여 롤플레잉 데이터 추출"""
        try:
            # JSON 형식으로 파싱 시도
            parsed = json.loads(output_text)
            return {
                "response": parsed.get("response", output_text),
                "emotion": parsed.get("emotion", None),
                "action": parsed.get("action", None)
            }
        except json.JSONDecodeError:
            # JSON 파싱 실패 시 원본 텍스트를 응답으로 사용
            logger.warning("롤플레잉 응답 JSON 파싱 실패, 원본 텍스트 사용")
            return {
                "response": output_text,
                "emotion": None,
                "action": None
            }

    def process_roleplay_request(self, request: RoleplayRequest) -> RoleplayResponse:
        """
        캐릭터 롤플레잉 채팅 요청 처리

        Args:
            request: 롤플레잉 요청 데이터

        Returns:
            RoleplayResponse: 롤플레잉 응답 데이터

        Raises:
            ChatServiceException: 처리 중 오류 발생 시
            ValidationException: 요청 데이터 검증 실패 시
        """
        try:
            logger.debug(f"롤플레잉 요청 처리 시작: {request.character_name}")

            # 요청 데이터 검증
            self._validate_request(request)

            # 시스템 프롬프트 생성
            system_prompt = self._build_system_prompt(request)

            # 대화 기록 변환
            conversation_history = [item.model_dump() for item in (request.conversation_history or [])]

            # 사용자 메시지
            user_message = {"role": "user", "content": request.user_prompt}

            # 메시지 리스트 구성
            messages = [
                {"role": "system", "content": system_prompt}
            ] + conversation_history + [user_message]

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
                max_tokens=request.max_tokens,
                temperature=request.temperature
            )

            # 응답 시간 측정
            response_time = self._measure_response_time(start_time)

            # 비용 계산
            cost = self._calculate_cost(openai_response, use_user_api_key)

            # 응답 파싱
            parsed_response = self._parse_response(openai_response.output_text)

            # 토큰 사용량 추출
            input_tokens, output_tokens, total_tokens, cached_tokens = self._extract_token_usage(
                openai_response, use_user_api_key
            )

            # RoleplayResponse 생성
            response = RoleplayResponse(
                id=openai_response.id,
                request_id=request.request_id,
                created_at=openai_response.created_at,
                status=openai_response.status,
                model=openai_response.model,
                character_response=parsed_response["response"],
                character_emotion=parsed_response["emotion"],
                character_action=parsed_response["action"],
                input_tokens=input_tokens,
                output_tokens=output_tokens,
                total_tokens=total_tokens,
                cached_tokens=cached_tokens,
                cost=cost,
                response_time=response_time,
                success=True,
                use_user_api_key=use_user_api_key
            )

            logger.info(f"롤플레잉 응답 처리 완료: {response.response_time:.2f}s (감정: {response.character_emotion})")
            return response

        except (ValidationException, OpenAIClientException):
            # 검증 에러와 OpenAI 에러는 그대로 재발생
            raise
        except Exception as e:
            error_msg = f"롤플레잉 요청 처리 중 예상치 못한 오류: {str(e)}"
            logger.error(error_msg)
            raise ChatServiceException(
                message=error_msg,
                error_code="ROLEPLAY_PROCESSING_ERROR",
                details={"request_id": request.request_id}
            )
