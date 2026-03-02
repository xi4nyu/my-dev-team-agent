"""
统一 LLM 客户端
支持 OpenAI 和 Anthropic 多种模型提供商
"""

from typing import Any, Dict, List, Optional, Callable, Generator
from dataclasses import dataclass

from openai import OpenAI
import anthropic

from config.settings import LLMConfig, LLMProvider


@dataclass
class LLMResponse:
    """LLM 响应"""

    content: str
    model: str
    usage: Optional[Dict[str, int]] = None


MessageList = List[Dict[str, str]]


class LLMClient:
    """统一 LLM 客户端"""

    def __init__(self, config: LLMConfig):
        self.config = config
        self._openai_client: Optional[OpenAI] = None
        self._anthropic_client: Optional[anthropic.Anthropic] = None

    @property
    def openai_client(self) -> OpenAI:
        if self._openai_client is None:
            self._openai_client = OpenAI(api_key=self.config.api_key)
        return self._openai_client

    @property
    def anthropic_client(self) -> anthropic.Anthropic:
        if self._anthropic_client is None:
            kwargs: Dict[str, str] = {"api_key": self.config.anthropic_api_key}
            if self.config.anthropic_base_url:
                kwargs["base_url"] = self.config.anthropic_base_url
            self._anthropic_client = anthropic.Anthropic(**kwargs)
        return self._anthropic_client

    def chat(
        self,
        messages: MessageList,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        **kwargs: Any,
    ) -> LLMResponse:
        """发送聊天请求

        Args:
            messages: 消息列表，格式为 [{"role": "user/assistant", "content": "..."}]
            temperature: 温度参数
            max_tokens: 最大 token 数
            **kwargs: 其他参数

        Returns:
            LLMResponse 对象
        """
        temperature = temperature or self.config.temperature
        max_tokens = max_tokens or self.config.max_tokens

        if self.config.provider == LLMProvider.OPENAI:
            return self._chat_openai(messages, temperature, max_tokens)
        elif self.config.provider == LLMProvider.ANTHROPIC:
            return self._chat_anthropic(messages, temperature, max_tokens)
        else:
            raise ValueError(f"Unsupported provider: {self.config.provider}")

    def chat_stream(
        self,
        messages: MessageList,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        on_chunk: Optional[Callable[[str], None]] = None,
    ) -> Generator[str, None, None]:
        """流式聊天请求

        Args:
            messages: 消息列表
            temperature: 温度参数
            max_tokens: 最大 token 数
            on_chunk: 每个chunk的回调函数

        Yields:
            生成的文本片段
        """
        temperature = temperature or self.config.temperature
        max_tokens = max_tokens or self.config.max_tokens

        if self.config.provider == LLMProvider.OPENAI:
            yield from self._chat_stream_openai(messages, temperature, max_tokens)
        elif self.config.provider == LLMProvider.ANTHROPIC:
            yield from self._chat_stream_anthropic(
                messages, temperature, max_tokens, on_chunk
            )
        else:
            raise ValueError(f"Unsupported provider: {self.config.provider}")

    def _chat_openai(
        self, messages: MessageList, temperature: float, max_tokens: int
    ) -> LLMResponse:
        """OpenAI chat"""
        response = self.openai_client.chat.completions.create(
            model=self.config.model,
            messages=messages,  # type: ignore[arg-type]
            temperature=temperature,
            max_tokens=max_tokens,
        )

        usage = response.usage
        return LLMResponse(
            content=response.choices[0].message.content or "",
            model=response.model,
            usage={
                "prompt_tokens": usage.prompt_tokens if usage else 0,
                "completion_tokens": usage.completion_tokens if usage else 0,
                "total_tokens": usage.total_tokens if usage else 0,
            },
        )

    def _chat_anthropic(
        self, messages: MessageList, temperature: float, max_tokens: int
    ) -> LLMResponse:
        """Anthropic chat"""
        system_message = ""
        filtered_messages: List[Dict[str, str]] = []

        for msg in messages:
            if msg.get("role") == "system":
                system_message = msg.get("content", "")
            else:
                filtered_messages.append(msg)

        response = self.anthropic_client.messages.create(
            model=self.config.model,
            system=system_message,
            messages=filtered_messages,  # type: ignore[arg-type]
            temperature=temperature,
            max_tokens=max_tokens,
        )

        content = "".join(
            block.text for block in response.content if hasattr(block, "text")
        )

        return LLMResponse(
            content=content,
            model=response.model,
            usage={
                "input_tokens": response.usage.input_tokens,
                "output_tokens": response.usage.output_tokens,
            },
        )

    def _chat_stream_openai(
        self,
        messages: MessageList,
        temperature: float,
        max_tokens: int,
    ) -> Generator[str, None, None]:
        """OpenAI 流式 chat"""
        response = self.openai_client.chat.completions.create(
            model=self.config.model,
            messages=messages,  # type: ignore[arg-type]
            temperature=temperature,
            max_tokens=max_tokens,
            stream=True,
        )

        for chunk in response:
            if chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content

    def _chat_stream_anthropic(
        self,
        messages: MessageList,
        temperature: float,
        max_tokens: int,
        on_chunk: Optional[Callable[[str], None]] = None,
    ) -> Generator[str, None, None]:
        """Anthropic 流式 chat"""
        system_message = ""
        filtered_messages: List[Dict[str, str]] = []

        for msg in messages:
            if msg.get("role") == "system":
                system_message = msg.get("content", "")
            else:
                filtered_messages.append(msg)

        with self.anthropic_client.messages.stream(
            model=self.config.model,
            system=system_message,
            messages=filtered_messages,  # type: ignore[arg-type]
            temperature=temperature,
            max_tokens=max_tokens,
        ) as stream:
            for text in stream.text_stream:
                if on_chunk:
                    on_chunk(text)
                yield text


def create_llm_client(config: LLMConfig) -> LLMClient:
    """创建 LLM 客户端的工厂函数"""
    return LLMClient(config)
