"""
Conversation Summary Service

대화 흐름 요약을 처리하는 서비스
"""

import time
import json
from typing import Dict, List, Any
from src.services.base_service import BaseService
from src.models.dto import ConversationSummaryRequest, ConversationSummaryResponse
from src.models.request_dto import History
from src.utils.logger import get_logger
from src.exceptions.chat_exceptions import (
    ChatServiceException,
    OpenAIClientException,
    ValidationException
)

logger = get_logger(__name__)


class ConversationSummaryService(BaseService):
    """대화 흐름 요약을 처리하는 서비스 클래스"""

    def _build_conversation_text(self, conversation_history: List[History], focus_on_recent: int = 0) -> str:
        """대화 기록을 텍스트로 변환"""
        if focus_on_recent > 0:
            history = conversation_history[-focus_on_recent:]
        else:
            history = conversation_history

        conversation_lines = []
        for idx, message in enumerate(history, 1):
            role = "사용자" if message.role == "user" else "AI"
            conversation_lines.append(f"[{idx}] {role}: {message.content}")

        return "\n".join(conversation_lines)

    def _calculate_conversation_stats(self, conversation_history: List[History]) -> Dict[str, Any]:
        """대화 통계 계산"""
        total_turns = len(conversation_history)
        user_turns = sum(1 for msg in conversation_history if msg.role == "user")
        ai_turns = sum(1 for msg in conversation_history if msg.role == "assistant")

        user_messages = [msg.content for msg in conversation_history if msg.role == "user"]
        ai_messages = [msg.content for msg in conversation_history if msg.role == "assistant"]

        avg_user_length = sum(len(msg) for msg in user_messages) / len(user_messages) if user_messages else 0
        avg_ai_length = sum(len(msg) for msg in ai_messages) / len(ai_messages) if ai_messages else 0

        return {
            "total_turns": total_turns,
            "user_turns": user_turns,
            "ai_turns": ai_turns,
            "avg_user_message_length": round(avg_user_length, 1),
            "avg_ai_message_length": round(avg_ai_length, 1)
        }

    def _validate_request(self, request: ConversationSummaryRequest) -> None:
        """요청 데이터 검증"""
        if not request.conversation_history or len(request.conversation_history) == 0:
            raise ValidationException(
                message="conversation_history는 필수 필드입니다.",
                field="conversation_history",
                value="empty"
            )

    def _build_system_prompt(self, request: ConversationSummaryRequest) -> str:
        """대화 요약용 시스템 프롬프트 생성"""
        # 대화 텍스트 생성
        conversation_text = self._build_conversation_text(
            request.conversation_history,
            request.focus_on_recent
        )

        return self._build_summary_system_prompt(request, conversation_text)

    def _build_summary_system_prompt(self, request: ConversationSummaryRequest, conversation_text: str) -> str:
        """대화 요약용 시스템 프롬프트 생성"""
        summary_length_guide = {
            "short": "1~2문장으로 매우 간결하게",
            "medium": "3~5문장으로 적절하게",
            "long": "상세하게 (6문장 이상)"
        }

        length_instruction = summary_length_guide.get(request.summary_length, "3~5문장으로 적절하게")

        prompt = f"""당신은 대화 내용을 요약하는 전문 AI입니다.

【요약할 대화】
{conversation_text}

【요약 요구사항】
1. 요약 길이: {length_instruction}
2. 대화의 주요 내용과 흐름을 파악하세요.
"""

        if request.include_topics:
            prompt += """3. 대화에서 다룬 주요 토픽들을 추출하세요 (최대 5개).
"""

        if request.include_emotion_flow:
            prompt += """4. 대화의 감정 흐름을 분석하세요 (각 턴별로 감정과 강도 추정).
"""

        prompt += """
【응답 형식】
응답은 반드시 아래 JSON 형식으로 작성하세요:
{
    "summary_text": "대화 요약 텍스트",
    "main_topics": ["토픽1", "토픽2", "토픽3"],
    "emotion_flow": [
        {"turn": 1, "emotion": "중립", "intensity": 0.5},
        {"turn": 2, "emotion": "기쁨", "intensity": 0.7}
    ]
}

예시:
{
    "summary_text": "사용자와 AI가 오늘 날씨와 주말 계획에 대해 대화했습니다. 사용자는 영화 관람을 계획 중이며, AI는 추천 영화를 제안했습니다.",
    "main_topics": ["날씨", "주말 계획", "영화"],
    "emotion_flow": [
        {"turn": 1, "emotion": "중립", "intensity": 0.5},
        {"turn": 3, "emotion": "기쁨", "intensity": 0.7},
        {"turn": 5, "emotion": "흥미", "intensity": 0.8}
    ]
}
"""
        return prompt

    def _parse_response(self, output_text: str) -> dict:
        """LLM 응답을 파싱하여 요약 데이터 추출"""
        try:
            # JSON 형식으로 파싱 시도
            parsed = json.loads(output_text)
            return {
                "summary_text": parsed.get("summary_text", output_text),
                "main_topics": parsed.get("main_topics", []),
                "emotion_flow": parsed.get("emotion_flow", [])
            }
        except json.JSONDecodeError:
            # JSON 파싱 실패 시 원본 텍스트를 요약으로 사용
            logger.warning("대화 요약 응답 JSON 파싱 실패, 원본 텍스트 사용")
            return {
                "summary_text": output_text,
                "main_topics": [],
                "emotion_flow": []
            }

    def process_summary_request(self, request: ConversationSummaryRequest) -> ConversationSummaryResponse:
        """
        대화 흐름 요약 요청 처리

        Args:
            request: 대화 요약 요청 데이터

        Returns:
            ConversationSummaryResponse: 대화 요약 응답 데이터

        Raises:
            ChatServiceException: 처리 중 오류 발생 시
            ValidationException: 요청 데이터 검증 실패 시
        """
        try:
            logger.debug(f"대화 요약 요청 처리 시작 (대화 턴 수: {len(request.conversation_history)})")

            # 요청 데이터 검증
            self._validate_request(request)

            # 대화 통계 계산
            conversation_stats = self._calculate_conversation_stats(request.conversation_history)

            # 시스템 프롬프트 생성
            system_prompt = self._build_system_prompt(request)

            # 메시지 리스트 구성
            messages = [
                {"role": "system", "content": system_prompt}
            ]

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
            input_tokens, output_tokens, total_tokens, _ = self._extract_token_usage(
                openai_response, use_user_api_key
            )

            # ConversationSummaryResponse 생성
            response = ConversationSummaryResponse(
                id=openai_response.id,
                request_id=request.request_id,
                created_at=openai_response.created_at,
                status=openai_response.status,
                model=openai_response.model,
                summary_text=parsed_response["summary_text"],
                summary_length=request.summary_length,
                main_topics=parsed_response["main_topics"] if request.include_topics else [],
                emotion_flow=parsed_response["emotion_flow"] if request.include_emotion_flow else [],
                conversation_stats=conversation_stats,
                input_tokens=input_tokens,
                output_tokens=output_tokens,
                total_tokens=total_tokens,
                cost=cost,
                response_time=response_time,
                success=True,
                use_user_api_key=use_user_api_key
            )

            logger.info(f"대화 요약 응답 처리 완료: {response.response_time:.2f}s (대화 턴: {conversation_stats['total_turns']})")
            return response

        except (ValidationException, OpenAIClientException):
            # 검증 에러와 OpenAI 에러는 그대로 재발생
            raise
        except Exception as e:
            error_msg = f"대화 요약 요청 처리 중 예상치 못한 오류: {str(e)}"
            logger.error(error_msg)
            raise ChatServiceException(
                message=error_msg,
                error_code="SUMMARY_PROCESSING_ERROR",
                details={"request_id": request.request_id}
            )
