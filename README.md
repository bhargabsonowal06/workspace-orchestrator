# Autonomous Workspace Orchestrator

A multi-domain AI orchestrator that acts as an autonomous Chief of Staff. This project leverages a swarm of specialized micro-agents to automate complex, cross-application workflows across Google Workspace.

## 🏗️ Architecture: Hierarchical Delegation
The system abandons the traditional single-prompt chatbot model in favor of a strict separation between cognitive reasoning and mechanical execution:
* **Master Orchestrator:** The root router that categorizes natural language intents.
* **Domain Routers (Gmail, Drive, Meet):** Managers that assess context, identify missing parameters, and delegate to sub-agents.
* **Task Sub-Agents:** Highly constrained specialists mapped to isolated Python tools. They never touch raw binary data, preventing token-limit crashes and API hallucinations.

## 🚀 Key Capabilities
* **Intelligent Communications (Gmail):** Reads threaded conversations, summarizes context, and drafts professional, context-aware replies.
* **File Bridging (Google Drive):** Actively searches folders and dynamically bridges Drive files into Gmail attachments. 
* **Schedule Management (Calendar & Meet):** Distinguishes between pending invites and accepted meetings, intelligently reschedules events, generates Google Meet links, and strictly enforces local timezone offsets such as Indian Standard Time.
* **Cross-Domain Autonomy:** If the agent attempts to read meeting notes but hits a 403 Forbidden error in Drive, it autonomously pivots to Gmail to draft and send an access request to the organizer.

## 🛠️ Tech Stack
* **Framework:** Google Agent Development Kit (ADK)
* **Intelligence:** Google Vertex AI running via local Google Cloud SDK configurations
* **APIs:** Google Workspace (Gmail, Drive, Calendar) authenticated via OAuth 2.0
* **Language:** Python

