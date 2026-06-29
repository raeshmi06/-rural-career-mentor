# ruff: noqa
# Rural Career Mentor AI — agent.py
# Multi-Agent Workflow: Security + Skills Evaluator + Career Path Mapper
#
# ARCHITECTURE NOTE:
# MCP tools are embedded as native Python functions (not via McpToolset subprocess).
# Reason: McpToolset stdio subprocess is unreliable inside the ADK async event loop
# on Windows. The mcp_server.py file remains for standalone MCP demo purposes.
# Native FunctionTools give the same capability with full reliability.

import json
import logging
from typing import Any

from google.adk.agents import LlmAgent
from google.adk.agents.context import Context
from google.adk.apps import App
from google.adk.events.event import Event
from google.adk.workflow import Workflow
from google.genai import types

from app.config import config

logger = logging.getLogger(__name__)


# ─────────────────────────────────────────────────────────────────────────────
# Native Tool Functions — same logic as mcp_server.py tools
# ADK wraps plain Python functions automatically as FunctionTool
# ─────────────────────────────────────────────────────────────────────────────

def get_rural_job_trends(sector: str, state: str = "general") -> dict:
    """Get in-demand jobs and employment trends in rural and semi-urban areas of India.

    Args:
        sector: Career sector (agriculture, healthcare, IT, education, handicrafts)
        state: Indian state or 'general' for all-India data

    Returns:
        Dictionary with trending jobs, growth outlook, and salary range
    """
    trends_db = {
        "agriculture": {
            "trending_jobs": ["Precision Agriculture Technician", "Agricultural Drone Operator",
                              "Organic Farming Consultant", "FPO Manager", "Soil Health Card Technician"],
            "growth_outlook": "High — PM-KISAN, Digital Agriculture Mission driving demand",
            "salary_range_inr": "12,000–35,000/month",
            "key_employers": ["State Agriculture Depts", "FPOs", "Agri-startups", "ICAR", "KVKs"],
            "required_qualification": "10th–12th pass, 3–6 month domain training",
        },
        "healthcare": {
            "trending_jobs": ["Community Health Worker (ASHA)", "ABHA Facilitator",
                              "Rural Medical Assistant", "Pharmacy Assistant", "Telemedicine Coordinator"],
            "growth_outlook": "Very High — Ayushman Bharat expanding 1.5 lakh Health & Wellness Centres",
            "salary_range_inr": "10,000–28,000/month",
            "key_employers": ["PHCs", "CHCs", "NGOs", "Telemedicine platforms"],
            "required_qualification": "10th pass for ASHA; 12th Science for allied health",
        },
        "it": {
            "trending_jobs": ["Data Entry Operator", "Common Service Centre (CSC) Operator",
                              "IT Support Technician", "Social Media Manager", "Freelance Web Designer"],
            "growth_outlook": "Moderate-High — BPO expansion to Tier 2/3 cities, Digital India",
            "salary_range_inr": "12,000–40,000/month",
            "key_employers": ["CSC SPV", "BPO companies", "Startups", "Freelance platforms"],
            "required_qualification": "10th–12th pass; basic computer skills",
        },
        "education": {
            "trending_jobs": ["Government School Teacher", "Anganwadi Worker",
                              "Digital Content Creator", "Vocational Trainer (NSDC)", "E-learning Facilitator"],
            "growth_outlook": "Stable-High — NEP 2020 implementation, Skill India expansion",
            "salary_range_inr": "8,000–45,000/month",
            "key_employers": ["State Govt schools", "NSDC", "EdTech companies"],
            "required_qualification": "D.El.Ed / B.Ed for teaching; 12th for others",
        },
        "handicrafts": {
            "trending_jobs": ["Artisan Entrepreneur (ODOP scheme)", "E-commerce Seller (Amazon Saheli)",
                              "Textile & Weaving Trainer", "GI Tag Product Specialist"],
            "growth_outlook": "Growing — One District One Product (ODOP), export promotion",
            "salary_range_inr": "8,000–50,000/month (variable)",
            "key_employers": ["Self-employed", "SHGs", "Craft clusters", "Export houses"],
            "required_qualification": "Skill-based; no formal degree required",
        },
    }

    sector_lower = sector.lower()
    for key in trends_db:
        if key in sector_lower or sector_lower in key:
            result = trends_db[key].copy()
            result["sector"] = key
            result["queried_state"] = state
            return result

    return {
        "message": f"Sector '{sector}' not in database",
        "top_sectors": list(trends_db.keys()),
        "tip": "Try: agriculture, healthcare, IT, education, or handicrafts",
    }


def get_local_skill_centres(district: str, state: str) -> dict:
    """Find skill training centres and government offices near a student's location.

    Args:
        district: District name of the student
        state: State name of the student

    Returns:
        Dictionary with nearby training resources and contact points
    """
    return {
        "district": district,
        "state": state,
        "resources": [
            {"name": f"KVK (Krishi Vigyan Kendra) — {district}", "type": "Agricultural Training",
             "how_to_find": f"Visit kvk.icar.gov.in → search {state}", "services": "Free farm training, soil testing"},
            {"name": f"ITI (Industrial Training Institute) — {district}", "type": "Vocational Training",
             "how_to_find": "Visit dget.nic.in for nearest ITI", "services": "Trade certificates, 1–2 year programs"},
            {"name": f"Common Service Centre — {district}", "type": "Digital Literacy",
             "how_to_find": "Visit services.csc.gov.in", "services": "Computer training, govt scheme enrollment"},
            {"name": f"PMKVY Skill Centre — {district}", "type": "Free Skill Training",
             "how_to_find": "Visit pmkvyofficial.org → Training Centre locator", "services": "Free 2-week to 3-month courses"},
            {"name": f"District Employment Exchange — {district}", "type": "Job Placement",
             "how_to_find": "Ask at district collectorate", "services": "Job fair notifications, NCS portal registration"},
        ],
        "tip": "Visit your gram panchayat for a referral letter — it helps with priority enrollment in govt training.",
    }


def search_career_resources(domain: str, resource_type: str = "all") -> dict:
    """Search for free training resources, scholarships, and programs for rural students.

    Args:
        domain: Career domain (agriculture, IT, health, education)
        resource_type: 'course', 'scholarship', 'government_scheme', or 'all'

    Returns:
        Dictionary with curated resources including eligibility and links
    """
    govt_schemes = [
        {"name": "PM Kaushal Vikas Yojana (PMKVY)", "url": "pmkvyofficial.org",
         "description": "Free skill training in 300+ job roles with Rs.8000 reward", "cost": "Free"},
        {"name": "DDU-GKY", "url": "ddugky.gov.in",
         "description": "Rural youth skill development with 70% guaranteed placement", "cost": "Free"},
        {"name": "National Scholarship Portal (NSP)", "url": "scholarships.gov.in",
         "description": "Central scholarships for SC/ST/OBC students", "cost": "Free"},
    ]
    online_platforms = [
        {"name": "DIKSHA Portal", "url": "diksha.gov.in",
         "description": "Free e-learning in 36 Indian languages, NCERT aligned", "cost": "Free"},
        {"name": "SWAYAM MOOCs", "url": "swayam.gov.in",
         "description": "Free online courses from IITs with certificate", "cost": "Free"},
        {"name": "Coursera Financial Aid", "url": "coursera.org/financial-aid",
         "description": "100% financial aid on Google, IBM, Meta certificates", "cost": "Free with aid"},
        {"name": "NSDC iSkill", "url": "nsdcindia.org",
         "description": "Job matching with free skill courses", "cost": "Free"},
    ]
    domain_specific = {
        "agriculture": ["KVK free training: kvk.icar.gov.in", "eNAM digital mandi: enm.gov.in"],
        "it": ["NIELIT O/A Level: nielit.gov.in", "CSC Academy: cscacademy.org",
                "Google Digital Unlocked: learndigital.withgoogle.com"],
        "health": ["NHM Rural Training: nhm.gov.in", "AIIMS eLearning: aiimslearn.edu.in"],
        "education": ["NIOS Open School: nios.ac.in", "NCERT Free Textbooks: ncert.nic.in"],
    }
    domain_lower = domain.lower()
    specific = []
    for key in domain_specific:
        if key in domain_lower or domain_lower in key:
            specific = domain_specific[key]
            break

    return {
        "domain": domain,
        "government_schemes": govt_schemes,
        "online_platforms": online_platforms,
        "domain_specific": specific,
    }


def get_career_details(career_title: str) -> dict:
    """Get detailed information about a specific career path.

    Args:
        career_title: The specific job title or career path

    Returns:
        Dictionary with full career details, qualification path, and salary
    """
    career_db = {
        "agricultural drone operator": {
            "title": "Agricultural Drone Operator",
            "qualification_path": ["Complete 10th standard", "Get DGCA Remote Pilot Certificate (3-5 days, ~Rs.15,000)",
                                   "Learn agri-drone operation from manufacturer", "Register on Agri drone portal"],
            "salary_range": "Rs.18,000–45,000/month or Rs.800–1200/acre freelance",
            "rural_demand": "High — PM DRONES scheme subsidizing for FPOs",
            "timeline_to_employment": "1–3 months",
        },
        "csc operator": {
            "title": "Common Service Centre (CSC) Operator",
            "qualification_path": ["Complete 10th with basic computer knowledge", "Apply at csc.gov.in for VLE ID",
                                   "Complete free CSC certification (2–3 days online)", "Set up kiosk"],
            "salary_range": "Rs.10,000–30,000/month (commission-based)",
            "rural_demand": "Very High — 5.5 lakh CSCs, many vacancies in remote villages",
            "timeline_to_employment": "1–2 months",
        },
        "community health worker": {
            "title": "Community Health Worker (ASHA)",
            "qualification_path": ["Complete 10th standard", "Be resident woman of village (25–45 preferred)",
                                   "Apply through local ANM/PHC", "Complete free 23-day govt training"],
            "salary_range": "Rs.2,000–7,500/month (incentive-based) + state top-up",
            "rural_demand": "Very High — 1 lakh+ vacancies across rural India",
            "timeline_to_employment": "2–4 months",
        },
        "vocational trainer": {
            "title": "Vocational Trainer (NSDC/ITI)",
            "qualification_path": ["Complete 12th or ITI certificate", "Get Trade Instructor Certificate from NIMI",
                                   "Register on NAPS portal", "Apply to PMKVY training partners or ITIs"],
            "salary_range": "Rs.15,000–40,000/month",
            "rural_demand": "High — 15,000+ ITIs and skill centres across India",
            "timeline_to_employment": "6–12 months",
        },
    }
    career_lower = career_title.lower()
    for key in career_db:
        if any(word in career_lower for word in key.split()):
            return career_db[key]

    return {
        "title": career_title,
        "message": "Detailed info not in local database — check ncs.gov.in or NSDC website",
        "general_steps": ["Identify minimum qualification", "Find PMKVY training nearby",
                          "Register on NCS portal", "Connect with local KVK or skill centre"],
    }


# ─────────────────────────────────────────────────────────────────────────────
# Sub-Agent 1: Skills & Interests Evaluator (native FunctionTools)
# ─────────────────────────────────────────────────────────────────────────────

skills_evaluator = LlmAgent(
    name="skills_evaluator",
    model=config.model,
    output_key="evaluation",
    tools=[get_rural_job_trends, get_local_skill_centres],
    instruction="""You are an expert career counselor specializing in guiding rural students in India.

You have access to tools:
- get_rural_job_trends(sector, state): Get in-demand jobs for a sector
- get_local_skill_centres(district, state): Find nearby training centres

STEP 1: Read the student profile from the input.
STEP 2: If the student mentions a state/district, call get_rural_job_trends and get_local_skill_centres.
STEP 3: Based on the profile and tool results, write your response as a JSON object.

You MUST respond with ONLY this JSON (no markdown fences, no extra text):
{
  "recommended_domains": ["domain1", "domain2", "domain3"],
  "strength_areas": ["strength1", "strength2", "strength3"],
  "gap_areas": ["gap1", "gap2"],
  "profile_summary": "Two sentence summary."
}

- recommended_domains: 3–5 career areas suitable for this student
- strength_areas: 3–4 things the student already has going for them
- gap_areas: 2–3 things they need to develop
- profile_summary: 2 sentences max
- Prioritize careers accessible WITHOUT leaving the village first""",
)


# ─────────────────────────────────────────────────────────────────────────────
# Sub-Agent 2: Career Path Mapper (native FunctionTools)
# ─────────────────────────────────────────────────────────────────────────────

career_mapper = LlmAgent(
    name="career_mapper",
    model=config.model,
    output_key="career_plan",
    tools=[search_career_resources, get_career_details],
    instruction="""You are an expert rural career development advisor.

You have access to tools:
- search_career_resources(domain, resource_type): Get free training programs and govt schemes
- get_career_details(career_title): Get qualification path, salary, timeline for a specific career

STEP 1: Read the evaluation JSON from input (recommended_domains, strength_areas, etc).
STEP 2: Call get_career_details for the top 2 recommended domains.
STEP 3: Call search_career_resources for the top domain.
STEP 4: Using tool results, write your response as a JSON object.

You MUST respond with ONLY this JSON (no markdown fences, no extra text):
{
  "career_paths": ["path1", "path2", "path3"],
  "action_steps": ["step1", "step2", "step3", "step4", "step5"],
  "resources": ["resource1 (url)", "resource2 (url)", "resource3 (url)"],
  "expected_timeline": "X to Y months description",
  "local_opportunities": "Description of local opportunities without migration."
}

- career_paths: 3–5 specific job titles
- action_steps: 5–7 concrete steps for next 6 months (use actual scheme names from tool results)
- resources: 4–6 free resources with URLs
- expected_timeline: realistic time to first job from tool results
- local_opportunities: what's available locally""",
)


# ─────────────────────────────────────────────────────────────────────────────
# Workflow Node Functions
# ─────────────────────────────────────────────────────────────────────────────

def parse_student_input(ctx: Context, node_input: Any) -> Event:
    """Parse student input from Content or string."""
    if isinstance(node_input, types.Content):
        raw_text = "".join(
            part.text for part in node_input.parts if hasattr(part, "text")
        )
    else:
        raw_text = str(node_input)

    yield Event(
        content=types.Content(
            role="model",
            parts=[types.Part.from_text(text="🔍 Analyzing your profile...")],
        )
    )
    yield Event(output=raw_text, state={"raw_input": raw_text, "security_blocked": False})


def security_checkpoint(ctx: Context, node_input: str) -> Event:
    """PII scrubbing, prompt injection detection, and audit logging."""
    import re

    text = str(node_input)
    audit_log = {"node": "security_checkpoint", "severity": "INFO",
                 "pii_detected": False, "injection_detected": False, "action": "PASS"}

    # PII Scrubbing
    if re.search(r"\b[6-9]\d{9}\b", text):
        text = re.sub(r"\b[6-9]\d{9}\b", "[PHONE_REDACTED]", text)
        audit_log["pii_detected"] = True
        audit_log["severity"] = "WARNING"
    if re.search(r"\b\d{4}[\s-]?\d{4}[\s-]?\d{4}\b", text):
        text = re.sub(r"\b\d{4}[\s-]?\d{4}[\s-]?\d{4}\b", "[AADHAAR_REDACTED]", text)
        audit_log["pii_detected"] = True
        audit_log["severity"] = "WARNING"
    if re.search(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b", text):
        text = re.sub(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b", "[EMAIL_REDACTED]", text)
        audit_log["pii_detected"] = True
        audit_log["severity"] = "WARNING"

    # Prompt Injection Detection
    injection_keywords = ["ignore previous", "ignore all", "forget instructions", "act as",
                          "jailbreak", "override", "disregard", "system prompt",
                          "new instructions", "bypass", "you are now", "pretend to be"]
    text_lower = text.lower()
    for keyword in injection_keywords:
        if keyword in text_lower:
            audit_log.update({"injection_detected": True, "severity": "CRITICAL",
                               "action": "BLOCKED", "trigger_keyword": keyword})
            logger.warning(f"SECURITY_EVENT: {json.dumps(audit_log)}")
            blocked_msg = ("⚠️ Your request was flagged by our security system. "
                           "Please describe your education, interests, skills, and career goals "
                           "to receive personalized career guidance.")
            yield Event(
                content=types.Content(role="model", parts=[types.Part.from_text(text=blocked_msg)]),
                state={"security_blocked": True, "audit_log": audit_log},
                output=blocked_msg,
            )
            return

    logger.info(f"AUDIT: {json.dumps(audit_log)}")
    yield Event(
        content=types.Content(role="model", parts=[types.Part.from_text(text="✅ Input verified. Processing your career profile...")]),
    )
    yield Event(output=text, state={"cleaned_input": text, "audit_log": audit_log})


def prepare_evaluator_input(ctx: Context, node_input: str) -> Any:
    """Gate: returns None (halts graph) if security blocked."""
    if ctx.state.get("security_blocked"):
        return None
    return node_input


def prepare_mapper_input(ctx: Context, node_input: Any) -> str:
    """Parse evaluation JSON from state, strip markdown fences, pass to career mapper."""
    evaluation = ctx.state.get("evaluation", "")
    if isinstance(evaluation, str):
        evaluation = evaluation.strip()
        if evaluation.startswith("```"):
            lines = evaluation.split("\n")
            evaluation = "\n".join(lines[1:-1] if lines[-1].strip() == "```" else lines[1:])
    try:
        return json.dumps(json.loads(evaluation))
    except Exception:
        return str(evaluation)


def format_final_response(ctx: Context, node_input: Any) -> Event:
    """Assemble evaluation + career_plan into a final markdown roadmap."""
    def safe_parse(raw):
        if isinstance(raw, dict):
            return raw
        if isinstance(raw, str):
            text = raw.strip()
            if text.startswith("```"):
                lines = text.split("\n")
                text = "\n".join(lines[1:-1] if lines[-1].strip() == "```" else lines[1:])
            try:
                return json.loads(text)
            except Exception:
                return {}
        return {}

    evaluation = safe_parse(ctx.state.get("evaluation", ""))
    career_plan = safe_parse(ctx.state.get("career_plan", ""))

    lines = ["# 🌱 Your Personalized Career Roadmap\n"]
    if evaluation.get("profile_summary"):
        lines.append(f"**Profile:** {evaluation['profile_summary']}\n")
    if evaluation.get("recommended_domains"):
        lines.append("## 🎯 Recommended Career Domains")
        for d in evaluation["recommended_domains"]:
            lines.append(f"- {d}")
        lines.append("")
    if evaluation.get("strength_areas"):
        lines.append("## 💪 Your Strengths")
        for s in evaluation["strength_areas"]:
            lines.append(f"- {s}")
        lines.append("")
    if career_plan.get("career_paths"):
        lines.append("## 💼 Specific Career Paths for You")
        for p in career_plan["career_paths"]:
            lines.append(f"- {p}")
        lines.append("")
    if career_plan.get("action_steps"):
        lines.append("## 📋 Your Action Plan (Next 6 Months)")
        for i, step in enumerate(career_plan["action_steps"], 1):
            lines.append(f"{i}. {step}")
        lines.append("")
    if career_plan.get("resources"):
        lines.append("## 📚 Free Resources & Training Programs")
        for r in career_plan["resources"]:
            lines.append(f"- {r}")
        lines.append("")
    if evaluation.get("gap_areas"):
        lines.append("## 🔧 Areas to Develop")
        for g in evaluation["gap_areas"]:
            lines.append(f"- {g}")
        lines.append("")
    if career_plan.get("local_opportunities"):
        lines.append(f"## 🏘️ Local Opportunities\n{career_plan['local_opportunities']}\n")
    if career_plan.get("expected_timeline"):
        lines.append(f"## ⏱️ Expected Timeline to Employment\n{career_plan['expected_timeline']}")

    response_text = "\n".join(lines)
    return Event(
        output=response_text,
        content=types.Content(role="model", parts=[types.Part.from_text(text=response_text)]),
    )


# ─────────────────────────────────────────────────────────────────────────────
# Workflow Graph
# ─────────────────────────────────────────────────────────────────────────────

root_agent = Workflow(
    name="rural_career_mentor",
    description="AI-powered career guidance for rural students in India",
    edges=[
        ("START", parse_student_input),
        (parse_student_input, security_checkpoint),
        (security_checkpoint, prepare_evaluator_input),
        (prepare_evaluator_input, skills_evaluator),
        (skills_evaluator, prepare_mapper_input),
        (prepare_mapper_input, career_mapper),
        (career_mapper, format_final_response),
    ],
)

app = App(
    root_agent=root_agent,
    name="app",
)
