from __future__ import annotations

import json
import os
from urllib.parse import urlsplit

import httpx
from pydantic import BaseModel, ConfigDict, Field

from .tools import route_material_intent

PROVIDERS = {
    "openai": ("OPENAI", "https://api.openai.com/v1"),
    "ruikon": ("RUIKON", "https://api.ruikon.com/v1"),
}


class Explanation(BaseModel):
    model_config = ConfigDict(extra="forbid")
    summary: str = Field(min_length=1, max_length=4000)
    suggested_actions: list[str] = Field(max_length=12)
    limitations: list[str] = Field(max_length=12)


class MaterialAIClient:
    def __init__(self):
        self.provider = os.getenv("MATERIAL_AI_PROVIDER", "").lower().strip()
        self.api_key = self.base_url = self.model = ""
        self.error = None
        if not self.provider:
            return
        if self.provider not in PROVIDERS:
            self.error = "unknown_provider"
            return
        prefix, default_url = PROVIDERS[self.provider]
        self.api_key = os.getenv(f"{prefix}_API_KEY", "").strip()
        self.model = os.getenv(f"{prefix}_MODEL", "").strip()
        self.base_url = os.getenv(f"{prefix}_BASE_URL", default_url).strip().rstrip("/")
        try:
            parsed = urlsplit(self.base_url)
            valid = parsed.scheme == "https" and parsed.hostname and not (
                parsed.username or parsed.password or parsed.query or parsed.fragment
            )
        except ValueError:
            valid = False
        if not self.api_key or not self.model or not valid:
            self.error = "invalid_provider_configuration"

    async def explain(self, instruction, facts):
        if not self.provider or self.error:
            return {"mode": "deterministic", "error": self.error,
                    "notice": "模型未配置或配置无效。已返回确定性业务结果。"}
        body = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": "根据输入的业务事实以中文解释并提出建议。禁止补造指标、审批或执行结论。只返回 JSON 对象，字段为 summary（字符串）、suggested_actions 与 limitations（字符串数组）。"},
                {"role": "user", "content": json.dumps(
                    {"instruction": instruction, "facts": facts}, ensure_ascii=False,
                )},
            ],
        }
        try:
            async with httpx.AsyncClient(timeout=25) as client:
                response = await client.post(f"{self.base_url}/chat/completions", json=body,
                                             headers={"Authorization": f"Bearer {self.api_key}"})
                response.raise_for_status()
                answer = response.json()["choices"][0]["message"]["content"]
                if not isinstance(answer, str) or not answer.strip() or len(answer) > 24000:
                    raise ValueError("Invalid model content")
            explanation = Explanation.model_validate_json(answer)
        except (httpx.HTTPError, httpx.InvalidURL, ValueError, TypeError, KeyError, IndexError) as error:
            return {"mode": "deterministic", "model": self.model, "error": type(error).__name__,
                    "notice": "模型调用失败。已返回确定性业务结果。"}
        return {"mode": "model_explanation", "model": self.model, "answer": explanation.summary,
                "model_analysis": explanation.model_dump()}

    async def chat(self, message):
        result = route_material_intent(message)
        model = await self.explain(message, result["data"])
        if not self.provider:
            model["mode"] = "local-tool-router"
        return {**result, **model}
