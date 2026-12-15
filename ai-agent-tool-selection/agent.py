"""
Agent module containing the core agent logic and tool functions.
"""
import os
import json
from typing import Dict, Any, List, Optional
import requests
from groq import Groq


DEFAULT_MODEL = "openai/gpt-oss-120b"

class SimpleAgent:
    """
    A simple AI agent that can fetch advice and search books using LLM routing.
    """

    def __init__(self):
        self.groq_api_key = os.environ.get("GROQ_API_KEY")
        self.model_name = os.environ.get("LLM_MODEL") or DEFAULT_MODEL

        if not self.groq_api_key:
            raise RuntimeError("Please set GROQ_API_KEY environment variable.")

        self.groq_client = Groq(api_key=self.groq_api_key)

        # Agent prompts
        self.router_system_prompt = (
            """
            You are a tiny router. Choose the best tool to use 
            based on the prompt with minimal arguments.
            These are the Available tools:
            - get_advice()
            - search_books(query: string)  

            Return STRICT ONE-LINE JSON ONLY (no extra words),
            examples responses:
            {"tool":"get_advice","args":{}}
            {"tool":"search_books","args":{"query":"Agatha Christie"}}
            {"tool":"none","args":{}}
            """
        )

        self.answer_system_prompt = (
            "You write short, beginner-friendly answers.\n"
            "If TOOL_RESULT is provided as JSON, summarize it clearly."
        )

    # Tool functions
    def fetch_random_advice(self) -> Dict[str, Any]:
        """
        Returns one short advice sentence from a public API.
        """
        try:
            response = requests.get("https://api.adviceslip.com/advice", timeout=10)
            response.raise_for_status()
            data = response.json()
            advice = (data or {}).get("slip", {}).get("advice")
            if not advice:
                return {"ok": False, "error": "No advice found"}
            return {"ok": True, "advice": advice}
        except Exception as exc:
            return {"ok": False, "error": f"Advice fetch failed: {exc}"}

    def simplify_books(self, items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Reduce raw Google Books output to a small, readable shape.
        """
        simple_list = []
        for item in items or []:
            info = item.get("volumeInfo", {})
            simple_list.append({
                "title": info.get("title"),
                "authors": info.get("authors"),
                "infoLink": info.get("infoLink"),
            })
        return simple_list

    def search_books_top3(self, query_text: str) -> Dict[str, Any]:
        """
        Search Google Books for 'query_text' and return exactly 3 items.
        """
        try:
            url = "https://www.googleapis.com/books/v1/volumes"
            params = {"q": query_text, "maxResults": 3}
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            items = data.get("items", [])[:3]
            return {"ok": True, "query": query_text, "results": self.simplify_books(items)}
        except Exception as exc:
            return {"ok": False, "error": f"Books search failed: {exc}"}

    # LLM helper functions
    def chat_with_model(self, messages: List[Dict[str, str]], temperature: float = 0.2) -> str:
        """
        Send messages to the configured Groq model (LLM_MODEL) and return the assistant text.
        """
        result = self.groq_client.chat.completions.create(
            model=self.model_name,
            temperature=temperature,
            messages=messages,
        )
        return result.choices[0].message.content.strip()

    def parse_json_object(self, text: str) -> Dict[str, Any]:
        """
        Extract the first {...} JSON object from a string and parse it.
        """
        s = text.strip()
        start = s.find("{")
        end = s.rfind("}")
        if start == -1 or end == -1 or end <= start:
            raise ValueError("No JSON object found in model output.")
        return json.loads(s[start:end + 1])

    # Agent core functions
    def route_tool(self, user_query: str) -> Dict[str, Any]:
        """
        Ask the LLM to pick: get_advice, search_books, or none.
        """
        router_reply = self.chat_with_model(
            messages=[
                {"role": "system", "content": self.router_system_prompt},
                {"role": "user", "content": user_query},
            ],
            temperature=0.0,
        )
        return self.parse_json_object(router_reply)

    def write_final_answer(self, user_query: str, tool_name: Optional[str], tool_result: Optional[Dict[str, Any]]) -> str:
        """
        Ask the LLM to turn raw tool JSON (if any) into a friendly sentence/list.
        """
        if tool_name and tool_result is not None:
            tool_json = json.dumps({"tool": tool_name, "result": tool_result}, ensure_ascii=False)
            return self.chat_with_model(
                messages=[
                    {"role": "system", "content": self.answer_system_prompt},
                    {"role": "user", "content": user_query},
                    {"role": "user", "content": f"TOOL_RESULT: {tool_json}"},
                ]
            )
        # No tool path
        return self.chat_with_model(
            messages=[
                {"role": "system", "content": self.answer_system_prompt},
                {"role": "user", "content": user_query},
                {"role": "user", "content": "No TOOL_RESULT available."},
            ]
        )

    def call_agent(self, user_query: str) -> Dict[str, Any]:
        """
        Orchestrate the full flow:
          1) route to tool (or none)
          2) run the tool (if any)
          3) compose a neat final answer
        """
        # 1) Ask the LLM which tool to use
        try:
            route = self.route_tool(user_query)
        except Exception:
            # fallback: if routing JSON fails, just answer directly
            answer = self.write_final_answer(user_query, None, None)
            return {"answer": answer, "used_tool": None, "tool_result": None}

        # Get the tool name that was chosen by the LLM
        tool_name = route.get("tool", "none")
        args = route.get("args", {}) or {}

        # 2) Execute the chosen tool
        tool_result = None
        if tool_name == "get_advice":
            tool_result = self.fetch_random_advice()
        elif tool_name == "search_books":
            query_text = str(args.get("query", "")).strip()
            tool_result = self.search_books_top3(query_text)
        else:
            tool_name = None  # treat 'none' as no tool

        # 3) Compose final answer with/without tool result using the LLM
        answer = self.write_final_answer(user_query, tool_name, tool_result)
        return {"answer": answer, "used_tool": tool_name, "tool_result": tool_result}
