import os
import time
from dotenv import load_dotenv
from google import genai
from google.genai import types
from groq import Groq
from tools import search_web

load_dotenv()

gemini_client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
groq_api_key = os.getenv("GROQ_API_KEY")
groq_client = Groq(api_key=groq_api_key) if groq_api_key else None

def call_gemini(system_prompt: str, user_prompt: str, model_id: str = "gemini-3.5-flash-lite") -> tuple[str, float]:
    """Calls Gemini and returns (response_text, time_taken_in_seconds)."""
    start_time = time.perf_counter()
    for attempt in range(3):
        try:
            response = gemini_client.models.generate_content(
                model=model_id,
                contents=user_prompt,
                config=types.GenerateContentConfig(system_instruction=system_prompt, temperature=0.7)
            )
            elapsed = round(time.perf_counter() - start_time, 2)
            return response.text, elapsed
        except Exception as e:
            if attempt < 2:
                time.sleep(2)
            else:
                elapsed = round(time.perf_counter() - start_time, 2)
                return f"[Gemini Agent Error]: {e}", elapsed

def call_groq(system_prompt: str, user_prompt: str, model_id: str = "llama-3.3-70b-versatile") -> tuple[str, float]:
    """Calls Groq and returns (response_text, time_taken_in_seconds) with Gemini fallback."""
    if not groq_client:
        return call_gemini(system_prompt, user_prompt)
    start_time = time.perf_counter()
    for attempt in range(2):
        try:
            response = groq_client.chat.completions.create(
                model=model_id,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.7
            )
            elapsed = round(time.perf_counter() - start_time, 2)
            return response.choices[0].message.content, elapsed
        except Exception:
            if attempt < 1:
                time.sleep(2)
            else:
                return call_gemini(system_prompt, user_prompt)

# ==========================================================
# SEQUENTIAL DEBATE FLOW:
# 1. Researcher -> 2. Critic -> 3. Rebuttal ->
# 4. Risk Reviewer -> 5. Cost/Time Analyzer -> 6. Judge
# ==========================================================

def run_researcher(topic: str) -> tuple[str, str, float]:
    """Step 1: Google Gemini 3.5 Flash-Lite"""
    search_context = search_web(topic)
    sys_prompt = (
        "You are Step 1: The Lead Researcher. Build a strong, evidence-backed opening argument "
        "FOR the topic using the web search results. Keep it under 160 words."
    )
    text, sec = call_gemini(sys_prompt, f"Topic: {topic}\n\nSearch Evidence:\n{search_context}", "gemini-3.5-flash-lite")
    return text, search_context, sec

def run_critic(topic: str, res_text: str) -> tuple[str, float]:
    """Step 2: OpenAI GPT-OSS 20B"""
    sys_prompt = (
        "You are Step 2: The Ruthless Critic. You MUST challenge the Researcher. "
        "Expose blind spots, weak logic, and counterarguments directly responding to the Researcher. "
        "Keep it under 160 words."
    )
    return call_groq(sys_prompt, f"Topic: {topic}\n\nResearcher's Case:\n{res_text}", "openai/gpt-oss-20b")

def run_rebuttal(topic: str, res_text: str, crit_text: str) -> tuple[str, float]:
    """Step 3: Meta Llama 3.1 8B Instant"""
    sys_prompt = (
        "You are Step 3: The Rebuttal Agent. Read both the Researcher and Critic. "
        "Defend the Researcher's strongest points against the Critic's attack and refine the proposal. "
        "Keep it under 160 words."
    )
    user_prompt = f"Topic: {topic}\n\n1. Researcher:\n{res_text}\n\n2. Critic:\n{crit_text}"
    return call_groq(sys_prompt, user_prompt, "llama-3.1-8b-instant")

def run_risk_reviewer(topic: str, res_text: str, crit_text: str, reb_text: str) -> tuple[str, float]:
    """Step 4: Alibaba Qwen 3 32B"""
    sys_prompt = (
        "You are Step 4: The Technical & Operational Risk Reviewer. Review the entire debate so far "
        "(Researcher, Critic, and Rebuttal) and uncover hidden failure points, security risks, "
        "and execution bottlenecks everyone missed. Keep it under 160 words."
    )
    user_prompt = (
        f"Topic: {topic}\n\n1. Researcher:\n{res_text}\n\n"
        f"2. Critic:\n{crit_text}\n\n3. Rebuttal:\n{reb_text}"
    )
    return call_groq(sys_prompt, user_prompt, "qwen/qwen3-32b")

def run_cost_analyzer(topic: str, timings: dict, res_text: str, crit_text: str, reb_text: str, risk_text: str) -> tuple[str, float]:
    """Step 5: Meta Llama 3.3 70B (Analyzes Agent Execution Time + Real-World Project Cost)"""
    timing_summary = "\n".join([f"- {agent}: {sec} seconds" for agent, sec in timings.items()])
    sys_prompt = (
        "You are Step 5: The Cost & Time Analyzer. You have two jobs:\n"
        "1. **AI Agent Speed Audit:** Analyze the exact seconds taken by each AI agent in this debate "
        "and identify which agent was fastest vs. slowest.\n"
        "2. **Real-World Implementation Cost & Time:** Estimate the real budget and timeline required "
        "to execute the debated decision. Keep it under 180 words."
    )
    user_prompt = (
        f"Topic: {topic}\n\nMeasured AI Agent Execution Times:\n{timing_summary}\n\n"
        f"Debate Summary:\nResearcher: {res_text}\nCritic: {crit_text}\nRebuttal: {reb_text}\nRisk: {risk_text}"
    )
    return call_groq(sys_prompt, user_prompt, "llama-3.3-70b-versatile")

def run_judge(topic: str, timings: dict, res_text: str, crit_text: str, reb_text: str, risk_text: str, cost_text: str) -> tuple[str, float]:
    """Step 6: Google Gemini 2.5 Flash (Final Verdict + Crowns Best Performing AI Agent)"""
    timing_summary = "\n".join([f"- {agent}: {sec}s" for agent, sec in timings.items()])
    sys_prompt = (
        "You are Step 6: The Executive Judge. You have watched the full 5-step multi-AI debate "
        "and seen how fast each AI model worked. Format your final ruling strictly into:\n"
        "1. **Final Decision & Verdict** (Clear recommendation based on the debate)\n"
        "2. **Key Debate Turning Point** (Which argument changed the outcome)\n"
        "3. **🏆 Best Performing AI Agent** (Pick ONE specific agent and its AI model—e.g., Critic [GPT-OSS 20B], "
        "Risk Reviewer [Qwen 3 32B], Cost Analyzer [Llama 3.3 70B], Researcher [Gemini 3.5], or Rebuttal [Llama 3.1]—"
        "and explain why it gave the sharpest, highest-value contribution relative to its speed)."
    )
    user_prompt = (
        f"Topic: {topic}\n\nAgent Timings:\n{timing_summary}\n\n"
        f"1. Researcher (Gemini 3.5 Flash-Lite):\n{res_text}\n\n"
        f"2. Critic (OpenAI GPT-OSS 20B):\n{crit_text}\n\n"
        f"3. Rebuttal (Meta Llama 3.1 8B):\n{reb_text}\n\n"
        f"4. Risk Reviewer (Alibaba Qwen 3 32B):\n{risk_text}\n\n"
        f"5. Cost & Time Analyzer (Meta Llama 3.3 70B):\n{cost_text}"
    )
    return call_gemini(sys_prompt, user_prompt, "gemini-3.5-flash-lite")
