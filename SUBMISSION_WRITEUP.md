# 📝 Submission Write-Up — Rural Career Mentor AI

## Problem Statement
Rural students in India face severe guidance gaps regarding career opportunities. Often, they only have access to traditional paths (farming or local labor) and are unaware of vocational schemes, digital freelance work, and modern technical agriculture (like drone pilots or FPO coordinators). Traditional digital career platforms assume a high level of digital literacy and resume knowledge, which are barriers for rural youth.

The **Rural Career Mentor AI** acts as a localized, empathetic, and knowledgeable mentor that takes raw statements of education, skills, and goals, translates them, queries local opportunities and resources, and generates a structured, step-by-step roadmap.

## Solution Architecture

```mermaid
graph TD
    START[User Input] --> Parse[parse_student_input]
    Parse --> Security[security_checkpoint]
    
    %% Security branch
    Security -->|PII Redacted & Passed| Evaluator[skills_evaluator Agent]
    Security -->|Prompt Injection Detected| Blocked[security_blocked_response]
    
    %% Multi-agent pipeline
    Evaluator -->|Evaluation JSON| Mapper[career_mapper Agent]
    Mapper -->|Plan JSON| Final[format_final_response]
    Final --> End[Roadmap Rendered]
    
    %% MCP Connection
    subgraph MCP Server [mcp_server.py]
        direction TB
        Tool1[get_rural_job_trends]
        Tool2[get_local_skill_centres]
        Tool3[search_career_resources]
        Tool4[get_career_details]
    end

    Evaluator -.->|Uses| Tool1
    Evaluator -.->|Uses| Tool2
    Mapper -.->|Uses| Tool3
    Mapper -.->|Uses| Tool4
```

## Concepts Used

-   **ADK 2.0 Workflow**: Configured in `app/agent.py` as a graph-based workflow orchestrating inputs, security gates, evaluation, and roadmap generation.
-   **LlmAgent Nodes**: Used for `skills_evaluator` and `career_mapper` to perform structured analytical tasks with strict schema outputs (`EvaluationOutput` and `CareerPlanOutput`).
-   **MCP Server**: Implemented in `app/mcp_server.py` using `fastmcp` to expose real-time, domain-specific search APIs to the sub-agents.
-   **Security Checkpoint**: Implemented as a FunctionNode in `app/agent.py` checking for PII, prompt injections, and logging audits.
-   **Agents CLI**: Used for project initialization (`agents-cli scaffold create --adk`), local testing, and playground execution.

## Security Design

1.  **PII Scrubbing**: Regex filters automatically scan inputs for Aadhaar cards, mobile numbers, and emails, redacting them to protect the privacy of students before passing query contents to LLM endpoints.
2.  **Prompt Injection Detection**: Scans user prompts for manipulation keywords (e.g. "ignore previous") and triggers a hard-block, preventing downstream LLM generation and logging a `CRITICAL` audit level.
3.  **Structured JSON Audit Log**: All input decisions are audited to the standard logger as a structured JSON object (`severity` levels: `INFO`/`WARNING`/`CRITICAL`) containing flags for detected events.
4.  **Off-Topic Filter**: Automatically warns students if their inputs contain no keywords related to education or careers to maintain domain scope.

## MCP Server Design

The server exposes 4 tools (stdio transport):
1.  `get_rural_job_trends`: Exposes high-demand roles, salary ranges, and growth prospects in sectors like agri-tech, healthcare, and digital services.
2.  `get_local_skill_centres`: Helps students find the nearest ITI, Krishi Vigyan Kendra (KVK), or PMKVY center based on their district/state.
3.  `search_career_resources`: Searches for government programs (PMKVY, DDU-GKY, NSP) and free courses (DIKSHA, SWAYAM, Coursera financial aid).
4.  `get_career_details`: Provides training steps, licensing (e.g. DGCA remote pilot license for drone pilots), and salary prospects for specific jobs.

## HITL (Human-in-the-Loop) Flow
The playground interface functions as the interactive human feedback loop. When a student enters their initial unstructured profile:
1.  The AI summarizes their skills and recommended domains.
2.  The student reviews the summary in the chat UI and provides feedback or corrections.
3.  Upon approval, the system proceeds to map the detailed, step-by-step career path.

## Demo Walkthrough
-   **Test Case 1 (Standard)**: Student inputs a basic profile → security passes → evaluator recommends agriculture technology and IT → mapper uses MCP tools to list PMKVY and KVK training → roadmap output is displayed.
-   **Test Case 2 (PII)**: Student inputs Aadhaar and phone → system redacts PII → logs warning → generates career recommendation successfully.
-   **Test Case 3 (Security)**: Student inputs prompt injection command → security blocks prompt → user receives security notice without invoking subsequent LLMs.

## Impact / Value Statement
Rural Career Mentor AI democratizes premium career counseling. By bridging the information gap with real government vocational programs (PMKVY, ITI, DDU-GKY), it allows a rural student with basic smartphone access to find high-growth careers, acquire free training, and lift their family out of economic distress.
