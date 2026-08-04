from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import httpx
from dotenv import load_dotenv

from .tools import route_material_intent

load_dotenv(Path(__file__).resolve().parents[1] / ".env", override=False)


class MaterialAIClient:
    def __init__(self) -> None:
        self.api_key = os.getenv("RUIKON_API_KEY") or os.getenv("OPENAI_API_KEY")
        self.base_url = os.getenv("RUIKON_BASE_URL") or os.getenv("OPENAI_BASE_URL") or "https://api.ruikon.com/v1"
        self.model = os.getenv("MATERIAL_AI_MODEL") or "gpt-5.4-mini"

    @property
    def enabled(self) -> bool:
        return bool(self.api_key)

    async def chat(self, message: str) -> dict[str, Any]:
        routed = route_material_intent(message)
        if not self.enabled:
            routed["mode"] = "local-tool-router"
            routed["notice"] = "未检测到本地AI密钥，已使用内置新材料工具路由完成结构化处理。"
            return routed

        system_prompt = (
            "你是新材料研发项目管理系统的AI助手。"
            "必须围绕材料体系、配方、工艺、表征、性能、成本、碳足迹和研发风险回答。"
            "已有工具调用结果会作为结构化数据输入，请生成适合系统界面展示的中文结论。"
        )
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": message},
                {"role": "tool", "content": str(routed["data"]), "tool_call_id": routed["tool"]},
            ],
            "store": False,
        }
        headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}
        try:
            async with httpx.AsyncClient(timeout=30) as client:
                response = await client.post(f"{self.base_url.rstrip('/')}/chat/completions", json=payload, headers=headers)
                response.raise_for_status()
                body = response.json()
            content = body["choices"][0]["message"]["content"]
            routed["answer"] = content
            routed["mode"] = "remote-ai-with-local-tools"
            return routed
        except Exception as exc:  # pragma: no cover - network failures depend on local credentials.
            routed["mode"] = "local-tool-router-fallback"
            routed["notice"] = f"远程AI调用失败，已回退到本地工具结果：{type(exc).__name__}"
            return routed
