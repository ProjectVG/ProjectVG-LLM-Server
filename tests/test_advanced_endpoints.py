"""
Advanced API 엔드포인트 테스트

Advanced API의 새로운 엔드포인트들을 테스트합니다:
- /llm/advanced/chat (범용 채팅)
- /llm/advanced/roleplay (캐릭터 롤플레잉)
- /llm/advanced/intent-analysis (의도 분석)
- /llm/advanced/conversation-summary (대화 요약)
"""

import unittest
from fastapi.testclient import TestClient
from app import app
import os

# 테스트용 API 키 설정
TEST_API_KEY = os.getenv("OPENAI_API_KEY", "")


class TestAdvancedEndpoints(unittest.TestCase):
    """Advanced API 엔드포인트 테스트"""

    @classmethod
    def setUpClass(cls):
        """테스트 클래스 초기화"""
        cls.client = TestClient(app)

    def test_01_advanced_root_endpoint(self):
        """Advanced 루트 엔드포인트 테스트"""
        print("\n=== Advanced 루트 엔드포인트 테스트 ===")
        response = self.client.get("/llm/advanced/")

        self.assertEqual(response.status_code, 200)
        data = response.json()

        self.assertIn("message", data)
        self.assertIn("version", data)
        self.assertEqual(data["version"], "2.0.0")
        print(f"✓ Advanced 루트 엔드포인트 정상: {data}")

    def test_02_advanced_health_check(self):
        """Advanced 헬스 체크 테스트"""
        print("\n=== Advanced 헬스 체크 테스트 ===")
        response = self.client.get("/llm/advanced/health")

        self.assertEqual(response.status_code, 200)
        data = response.json()

        self.assertEqual(data["status"], "healthy")
        self.assertIn("services", data)
        print(f"✓ Advanced 헬스 체크 정상: {data}")

    @unittest.skipIf(not TEST_API_KEY, "OPENAI_API_KEY 환경 변수가 설정되지 않음")
    def test_03_advanced_chat_endpoint(self):
        """Advanced 범용 채팅 엔드포인트 테스트"""
        print("\n=== Advanced 범용 채팅 엔드포인트 테스트 ===")

        request_data = {
            "request_id": "test_advanced_chat_001",
            "system_prompt": "당신은 친절한 AI 어시스턴트입니다.",
            "user_prompt": "안녕하세요! 오늘 날씨가 어때요?",
            "temperature": 0.7,
            "max_tokens": 100,
            "model": "gpt-4o-mini"
        }

        response = self.client.post("/llm/advanced/chat", json=request_data)

        self.assertEqual(response.status_code, 200)
        data = response.json()

        self.assertTrue(data["success"])
        self.assertIsNotNone(data["output_text"])
        self.assertGreater(len(data["output_text"]), 0)

        print(f"✓ V2 채팅 응답: {data['output_text'][:100]}...")
        print(f"  - 응답 시간: {data['response_time']:.2f}s")
        print(f"  - 토큰 사용: {data['total_tokens']}")

    @unittest.skipIf(not TEST_API_KEY, "OPENAI_API_KEY 환경 변수가 설정되지 않음")
    def test_04_roleplay_endpoint(self):
        """캐릭터 롤플레잉 엔드포인트 테스트"""
        print("\n=== 캐릭터 롤플레잉 엔드포인트 테스트 ===")

        request_data = {
            "request_id": "test_roleplay_001",
            "character_name": "루나",
            "character_persona": "밝고 쾌활한 고양이 소녀. 귀여운 말투를 사용하며 '냥'을 자주 붙인다.",
            "character_emotion": "기쁨",
            "user_prompt": "안녕! 오늘 뭐 하고 있어?",
            "conversation_history": [],
            "memory_context": "루나는 주인을 매우 좋아하며 함께 있는 것을 좋아한다.",
            "temperature": 0.8,
            "max_tokens": 200,
            "model": "gpt-4o-mini"
        }

        response = self.client.post("/llm/advanced/roleplay", json=request_data)

        self.assertEqual(response.status_code, 200)
        data = response.json()

        self.assertTrue(data["success"])
        self.assertIsNotNone(data["character_response"])
        self.assertGreater(len(data["character_response"]), 0)

        print(f"✓ 롤플레잉 응답:")
        print(f"  - 캐릭터: {request_data['character_name']}")
        print(f"  - 응답: {data['character_response'][:150]}...")
        print(f"  - 감정: {data.get('character_emotion', 'N/A')}")
        print(f"  - 행동: {data.get('character_action', 'N/A')}")
        print(f"  - 응답 시간: {data['response_time']:.2f}s")

    @unittest.skipIf(not TEST_API_KEY, "OPENAI_API_KEY 환경 변수가 설정되지 않음")
    def test_05_intent_analysis_endpoint(self):
        """의도 분석 엔드포인트 테스트"""
        print("\n=== 의도 분석 엔드포인트 테스트 ===")

        request_data = {
            "request_id": "test_intent_001",
            "user_prompt": "오늘 강남역에서 엄마랑 3시에 만나기로 했는데 어디서 만나기로 했더라?",
            "conversation_context": [],
            "intent_categories": ["질문", "요청", "감정표현", "일상대화", "정보제공", "기타"],
            "extract_entities": True,
            "temperature": 0.3,
            "model": "gpt-4o-mini"
        }

        response = self.client.post("/llm/advanced/intent-analysis", json=request_data)

        self.assertEqual(response.status_code, 200)
        data = response.json()

        self.assertTrue(data["success"])
        self.assertIsNotNone(data["primary_intent"])
        self.assertIsNotNone(data["intent_confidence"])

        print(f"✓ 의도 분석 결과:")
        print(f"  - 주요 의도: {data['primary_intent']}")
        print(f"  - 신뢰도: {data['intent_confidence']:.2f}")
        print(f"  - 부가 의도: {data.get('secondary_intents', [])}")
        print(f"  - 추출 엔티티: {data.get('extracted_entities', {})}")
        print(f"  - 감정: {data.get('sentiment', 'N/A')}")
        print(f"  - 응답 시간: {data['response_time']:.2f}s")

    @unittest.skipIf(not TEST_API_KEY, "OPENAI_API_KEY 환경 변수가 설정되지 않음")
    def test_06_conversation_summary_endpoint(self):
        """대화 요약 엔드포인트 테스트"""
        print("\n=== 대화 요약 엔드포인트 테스트 ===")

        request_data = {
            "request_id": "test_summary_001",
            "conversation_history": [
                {"role": "user", "content": "오늘 날씨가 어때?"},
                {"role": "assistant", "content": "오늘은 맑고 화창한 날씨입니다."},
                {"role": "user", "content": "그럼 주말에 뭐 할까?"},
                {"role": "assistant", "content": "날씨가 좋으니 야외 활동을 추천드립니다. 등산이나 공원 산책은 어떠세요?"},
                {"role": "user", "content": "좋아! 그럼 영화는 어때?"},
                {"role": "assistant", "content": "영화 관람도 좋은 선택입니다. 최근 개봉한 액션 영화나 코미디 영화를 추천드립니다."}
            ],
            "summary_length": "medium",
            "include_topics": True,
            "include_emotion_flow": True,
            "focus_on_recent": 0,
            "temperature": 0.5,
            "max_tokens": 500,
            "model": "gpt-4o-mini"
        }

        response = self.client.post("/llm/advanced/conversation-summary", json=request_data)

        self.assertEqual(response.status_code, 200)
        data = response.json()

        self.assertTrue(data["success"])
        self.assertIsNotNone(data["summary_text"])
        self.assertGreater(len(data["summary_text"]), 0)

        print(f"✓ 대화 요약 결과:")
        print(f"  - 요약: {data['summary_text'][:200]}...")
        print(f"  - 주요 토픽: {data.get('main_topics', [])}")
        print(f"  - 감정 흐름: {data.get('emotion_flow', [])}")
        print(f"  - 대화 통계: {data.get('conversation_stats', {})}")
        print(f"  - 응답 시간: {data['response_time']:.2f}s")

    def test_07_validation_error_handling(self):
        """Advanced 엔드포인트 검증 에러 처리 테스트"""
        print("\n=== Advanced 검증 에러 처리 테스트 ===")

        # 1. 롤플레잉: character_name 누락
        request_data = {
            "character_persona": "테스트 페르소나",
            "user_prompt": "안녕"
        }
        response = self.client.post("/llm/advanced/roleplay", json=request_data)
        self.assertEqual(response.status_code, 422)  # Validation Error
        print(f"✓ character_name 누락 시 422 에러 반환")

        # 2. 의도 분석: user_prompt 누락
        request_data = {}
        response = self.client.post("/llm/advanced/intent-analysis", json=request_data)
        self.assertEqual(response.status_code, 422)
        print(f"✓ user_prompt 누락 시 422 에러 반환")

        # 3. 대화 요약: conversation_history 누락
        request_data = {}
        response = self.client.post("/llm/advanced/conversation-summary", json=request_data)
        self.assertEqual(response.status_code, 422)
        print(f"✓ conversation_history 누락 시 422 에러 반환")


def run_advanced_tests():
    """Advanced 테스트 실행"""
    suite = unittest.TestLoader().loadTestsFromTestCase(TestAdvancedEndpoints)
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    return result.wasSuccessful()


if __name__ == "__main__":
    print("=" * 80)
    print("LLM Server Advanced API 엔드포인트 테스트 시작")
    print("=" * 80)

    success = run_advanced_tests()

    print("\n" + "=" * 80)
    if success:
        print("✓ 모든 Advanced 테스트 통과!")
    else:
        print("✗ 일부 Advanced 테스트 실패")
    print("=" * 80)
