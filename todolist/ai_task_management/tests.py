from unittest.mock import Mock, patch

from django.test import SimpleTestCase

from ai_task_management.provider import (
    DEFAULT_GROQ_MODEL,
    GROQ_CHAT_COMPLETIONS_URL,
    GroqModel,
)


class GroqModelTests(SimpleTestCase):
    @patch.dict(
        "os.environ",
        {"GROQ_API_KEY": "test-key", "GROQ_MODEL": "test-model"},
        clear=True,
    )
    @patch("ai_task_management.provider.requests.post")
    def test_generate_content_sends_chat_completion_request(self, post):
        response = Mock()
        response.json.return_value = {
            "choices": [{"message": {"content": "Generated text"}}]
        }
        post.return_value = response

        result = GroqModel().generate_content(
            "Create a schedule",
            generation_config={"temperature": 0.5, "max_output_tokens": 500},
        )

        self.assertEqual(result.text, "Generated text")
        post.assert_called_once_with(
            GROQ_CHAT_COMPLETIONS_URL,
            headers={"Authorization": "Bearer test-key"},
            json={
                "model": "test-model",
                "messages": [{"role": "user", "content": "Create a schedule"}],
                "temperature": 0.5,
                "max_tokens": 500,
            },
            timeout=60,
        )
        response.raise_for_status.assert_called_once_with()

    @patch.dict("os.environ", {}, clear=True)
    @patch("ai_task_management.provider.requests.post")
    def test_generate_content_requires_api_key(self, post):
        with self.assertRaisesRegex(RuntimeError, "GROQ_API_KEY is not configured"):
            GroqModel().generate_content("Create a schedule")

        post.assert_not_called()

    def test_empty_model_setting_uses_default(self):
        with patch.dict("os.environ", {"GROQ_MODEL": ""}, clear=True):
            self.assertEqual(GroqModel().model_name, DEFAULT_GROQ_MODEL)
