"""
Base Service for Advanced LLM APIs

모든 Advanced API 서비스의 공통 로직을 제공하는 베이스 클래스입니다.
"""

import time
from typing import Optional, Tuple
from abc import ABC, abstractmethod
from src.external.openai_client import OpenAIClient
from src.utils.logger import get_logger
from src.utils.cost_calculator import LLMCostCalculator
from src.config.config import OPENAI_API_KEY
from openai.types.responses import Response
from src.exceptions.chat_exceptions import ConfigurationException

logger = get_logger(__name__)


class BaseService(ABC):
    """Advanced API 서비스의 베이스 클래스"""

    def __init__(self):
        """서비스 초기화"""
        self.openai_client = OpenAIClient()
        self.default_api_key = self._load_default_api_key()

    def _load_default_api_key(self) -> Optional[str]:
        """
        기본 API Key 로드

        Returns:
            str | None: API Key 또는 None
        """
        if OPENAI_API_KEY:
            logger.info(f"성공적으로 OPENAI_API_KEY를 불러왔습니다: {OPENAI_API_KEY[:4]}****")
            return OPENAI_API_KEY
        else:
            logger.warning("OPENAI_API_KEY가 설정되지 않았습니다. 사용자 API Key만 사용 가능합니다.")
            return None

    def _select_api_key(self, request_api_key: Optional[str] = None, use_user_api_key: bool = False) -> str:
        """
        API Key 선택

        Args:
            request_api_key: 요청에 포함된 사용자 API Key
            use_user_api_key: 사용자 API Key 사용 여부

        Returns:
            str: 선택된 API Key

        Raises:
            ConfigurationException: 사용 가능한 API Key가 없는 경우
        """
        if use_user_api_key and request_api_key:
            logger.debug("사용자 API Key 사용")
            return request_api_key
        elif self.default_api_key:
            logger.debug("기본 API Key 사용")
            return self.default_api_key
        else:
            raise ConfigurationException("사용 가능한 API Key가 없습니다.", config_key="OPENAI_API_KEY")

    def _calculate_cost(self, openai_response: Response, use_user_api_key: bool = False) -> int:
        """
        OpenAI 응답 기반 비용 계산

        Args:
            openai_response: OpenAI API 응답
            use_user_api_key: 사용자 API Key 사용 여부 (True면 비용 0)

        Returns:
            int: 계산된 비용 (밀리센트 단위)
        """
        if use_user_api_key:
            return 0

        try:
            input_tokens = getattr(openai_response.usage, 'input_tokens', 0)
            output_tokens = getattr(openai_response.usage, 'output_tokens', 0)

            # 캐시된 토큰 추출
            cached_tokens = 0
            if hasattr(openai_response.usage, 'input_tokens_details'):
                input_tokens_details = openai_response.usage.input_tokens_details
                if input_tokens_details and hasattr(input_tokens_details, 'cached_tokens'):
                    cached_tokens = getattr(input_tokens_details, 'cached_tokens', 0)

            # 추론 토큰 추출 (o-series 모델용)
            reasoning_tokens = 0
            if hasattr(openai_response.usage, 'output_tokens_details'):
                output_tokens_details = openai_response.usage.output_tokens_details
                if output_tokens_details and hasattr(output_tokens_details, 'reasoning_tokens'):
                    reasoning_tokens = getattr(output_tokens_details, 'reasoning_tokens', 0)

            cost = LLMCostCalculator.calculate_cost(
                model=openai_response.model,
                input_tokens=input_tokens,
                output_tokens=output_tokens,
                cached_tokens=cached_tokens,
                reasoning_tokens=reasoning_tokens
            )

            logger.debug(f"비용 계산 완료: {cost} 밀리센트")
            return cost

        except Exception as e:
            logger.warning(f"비용 계산 중 오류 발생: {str(e)}, 기본값 0 사용")
            return 0

    def _extract_token_usage(self, openai_response: Response, use_user_api_key: bool = False) -> Tuple[int, int, int, int]:
        """
        OpenAI 응답에서 토큰 사용량 추출

        Args:
            openai_response: OpenAI API 응답
            use_user_api_key: 사용자 API Key 사용 여부 (True면 토큰 수 0)

        Returns:
            Tuple[int, int, int, int]: (input_tokens, output_tokens, total_tokens, cached_tokens)
        """
        if use_user_api_key:
            return 0, 0, 0, 0

        input_tokens = openai_response.usage.input_tokens
        output_tokens = openai_response.usage.output_tokens
        total_tokens = openai_response.usage.total_tokens

        cached_tokens = 0
        if hasattr(openai_response.usage, 'input_tokens_details'):
            input_tokens_details = openai_response.usage.input_tokens_details
            if input_tokens_details and hasattr(input_tokens_details, 'cached_tokens'):
                cached_tokens = getattr(input_tokens_details, 'cached_tokens', 0)

        return input_tokens, output_tokens, total_tokens, cached_tokens

    def _measure_response_time(self, start_time: float) -> float:
        """
        응답 시간 측정 및 검증

        Args:
            start_time: perf_counter()로 측정한 시작 시간

        Returns:
            float: 응답 시간 (초 단위, 음수인 경우 0.0 반환)
        """
        response_time = time.perf_counter() - start_time
        if response_time < 0:
            logger.warning(f"음수 응답 시간 감지: {response_time:.2f}s, 0으로 조정")
            return 0.0
        return response_time

    @abstractmethod
    def _validate_request(self, request) -> None:
        """
        요청 데이터 검증 (각 서비스에서 구현)

        Args:
            request: 서비스별 요청 DTO

        Raises:
            ValidationException: 검증 실패 시
        """
        pass

    @abstractmethod
    def _build_system_prompt(self, request) -> str:
        """
        시스템 프롬프트 생성 (각 서비스에서 구현)

        Args:
            request: 서비스별 요청 DTO

        Returns:
            str: 생성된 시스템 프롬프트
        """
        pass

    @abstractmethod
    def _parse_response(self, output_text: str) -> dict:
        """
        LLM 응답 파싱 (각 서비스에서 구현)

        Args:
            output_text: OpenAI API 응답 텍스트

        Returns:
            dict: 파싱된 응답 데이터
        """
        pass
