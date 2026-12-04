"""
WatsonX AI Engine — handles all IBM WatsonX API interactions
"""
import requests
import json
from config import Config


class WatsonXEngine:
    """Core engine for interacting with IBM WatsonX AI APIs."""

    IAM_TOKEN_URL = "https://iam.cloud.ibm.com/identity/token"

    def __init__(self):
        self.api_key = Config.WATSONX_API_KEY
        self.project_id = Config.WATSONX_PROJECT_ID
        self.base_url = Config.WATSONX_URL.rstrip("/")
        self.model_id = Config.DEFAULT_MODEL
        self._iam_token = None

    # ------------------------------------------------------------------
    # IAM token management
    # ------------------------------------------------------------------
    def _get_iam_token(self) -> str:
        """Fetch a fresh IAM bearer token using the API key."""
        headers = {"Content-Type": "application/x-www-form-urlencoded"}
        data = {
            "grant_type": "urn:ibm:params:oauth:grant-type:apikey",
            "apikey": self.api_key,
        }
        response = requests.post(self.IAM_TOKEN_URL, headers=headers, data=data, timeout=30)
        response.raise_for_status()
        self._iam_token = response.json()["access_token"]
        return self._iam_token

    def _auth_headers(self) -> dict:
        token = self._get_iam_token()
        return {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        }

    # ------------------------------------------------------------------
    # Text generation
    # ------------------------------------------------------------------
    def generate(
        self,
        prompt: str,
        model_id: str = None,
        max_new_tokens: int = None,
        temperature: float = None,
        stop_sequences: list = None,
    ) -> dict:
        """
        Call the WatsonX /ml/v1/text/generation endpoint.
        Returns {"generated_text": str, "stop_reason": str, "model_id": str}
        """
        url = f"{self.base_url}/ml/v1/text/generation?version=2023-05-29"
        payload = {
            "model_id": model_id or self.model_id,
            "input": prompt,
            "project_id": self.project_id,
            "parameters": {
                "decoding_method": "greedy",
                "max_new_tokens": max_new_tokens or Config.MAX_TOKENS,
                "temperature": temperature or Config.TEMPERATURE,
                "repetition_penalty": 1.1,
            },
        }
        if stop_sequences:
            payload["parameters"]["stop_sequences"] = stop_sequences

        resp = requests.post(url, headers=self._auth_headers(), json=payload, timeout=120)
        resp.raise_for_status()
        result = resp.json()
        generated = result.get("results", [{}])[0]
        return {
            "generated_text": generated.get("generated_text", "").strip(),
            "stop_reason": generated.get("stop_reason", ""),
            "model_id": result.get("model_id", model_id or self.model_id),
            "input_token_count": generated.get("input_token_count", 0),
            "generated_token_count": generated.get("generated_token_count", 0),
        }

    # ------------------------------------------------------------------
    # Convenience wrappers
    # ------------------------------------------------------------------
    def summarize(self, text: str, style: str = "concise") -> str:
        style_map = {
            "concise": "Write a concise 3-5 sentence summary",
            "detailed": "Write a detailed, structured summary with key points",
            "bullet": "Summarize as a bulleted list of key insights",
            "academic": "Write an academic-style abstract",
        }
        instruction = style_map.get(style, style_map["concise"])
        prompt = (
            f"[INST] {instruction} of the following text. "
            f"Be clear, factual, and informative.\n\nText:\n{text[:6000]}\n\nSummary: [/INST]"
        )
        result = self.generate(prompt, max_new_tokens=512)
        return result["generated_text"]

    def answer_question(self, question: str, context: str = "") -> str:
        if context:
            prompt = (
                f"[INST] Answer the following question based on the provided context. "
                f"Be thorough and accurate.\n\n"
                f"Context:\n{context[:5000]}\n\n"
                f"Question: {question}\n\nAnswer: [/INST]"
            )
        else:
            prompt = (
                f"[INST] Answer the following research question thoroughly and accurately.\n\n"
                f"Question: {question}\n\nAnswer: [/INST]"
            )
        result = self.generate(prompt, max_new_tokens=1024)
        return result["generated_text"]

    def analyze_research(self, topic: str, sources: list) -> dict:
        combined = "\n\n---\n\n".join(
            [f"Source {i+1}: {s.get('title','')}\n{s.get('content','')[:1000]}"
             for i, s in enumerate(sources[:5])]
        )
        prompt = (
            f"[INST] You are a research analyst. Analyze the following sources on '{topic}' and provide:\n"
            f"1. Key Findings (3-5 bullet points)\n"
            f"2. Main Themes\n"
            f"3. Research Gaps\n"
            f"4. Conclusion\n\n"
            f"Sources:\n{combined}\n\n"
            f"Analysis: [/INST]"
        )
        result = self.generate(prompt, max_new_tokens=1500)
        return {"analysis": result["generated_text"], "sources_used": len(sources)}

    def generate_research_report(self, topic: str, findings: str) -> str:
        prompt = (
            f"[INST] Write a comprehensive research report on '{topic}' based on these findings:\n\n"
            f"{findings[:4000]}\n\n"
            f"The report should include: Executive Summary, Introduction, Key Findings, "
            f"Analysis, Implications, and Conclusion.\n\nReport: [/INST]"
        )
        result = self.generate(prompt, max_new_tokens=2048)
        return result["generated_text"]

    def list_available_models(self) -> list:
        """Fetch available foundation models from WatsonX."""
        try:
            url = f"{self.base_url}/ml/v1/foundation_model_specs?version=2023-05-29&limit=50"
            resp = requests.get(url, headers=self._auth_headers(), timeout=30)
            resp.raise_for_status()
            models = resp.json().get("resources", [])
            return [
                {
                    "id": m.get("model_id"),
                    "name": m.get("label", m.get("model_id")),
                    "provider": m.get("provider", "IBM"),
                    "tasks": [t.get("id") for t in m.get("tasks", [])],
                }
                for m in models
            ]
        except Exception:
            return [
                {"id": "ibm/granite-13b-instruct-v2", "name": "Granite 13B Instruct v2", "provider": "IBM"},
                {"id": "ibm/granite-20b-multilingual", "name": "Granite 20B Multilingual", "provider": "IBM"},
                {"id": "meta-llama/llama-3-70b-instruct", "name": "Llama 3 70B Instruct", "provider": "Meta"},
                {"id": "mistralai/mixtral-8x7b-instruct-v01", "name": "Mixtral 8x7B Instruct", "provider": "Mistral"},
            ]
