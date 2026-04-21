"""
Payment Gateway Tenders Agent
Lists and searches tenders related to payment gateway services using Claude.
"""

import json
import os
from datetime import date
from typing import Any

import anthropic

# ---------------------------------------------------------------------------
# Sample tender dataset
# ---------------------------------------------------------------------------

TENDERS: list[dict[str, Any]] = [
    {
        "id": "TND-001",
        "title": "Payment Gateway Integration for National E-Commerce Portal",
        "issuer": "Ministry of Commerce & Industry",
        "category": "Payment Gateway",
        "status": "open",
        "published_date": "2026-04-01",
        "deadline": "2026-05-15",
        "budget_usd": 500_000,
        "description": (
            "Procurement of a secure, PCI-DSS compliant payment gateway solution "
            "supporting credit/debit cards, UPI, net banking, and wallets for the "
            "national e-commerce portal serving 10 million monthly users."
        ),
        "requirements": [
            "PCI-DSS Level 1 certified",
            "Support for 20+ payment methods",
            "99.99% uptime SLA",
            "Fraud detection & chargeback management",
            "Real-time transaction dashboard",
        ],
        "contact": "tenders@commerce.gov.in",
    },
    {
        "id": "TND-002",
        "title": "Multi-Currency Payment Gateway for Airport Retail Services",
        "issuer": "Airports Authority of India",
        "category": "Payment Gateway",
        "status": "open",
        "published_date": "2026-04-05",
        "deadline": "2026-05-30",
        "budget_usd": 250_000,
        "description": (
            "End-to-end multi-currency payment processing solution for 25 international "
            "airports covering duty-free retail, food & beverage, and lounge services."
        ),
        "requirements": [
            "Support 50+ currencies with live FX rates",
            "Contactless & NFC payment support",
            "Offline transaction capability",
            "Integration with existing POS systems",
        ],
        "contact": "procurement@aai.aero",
    },
    {
        "id": "TND-003",
        "title": "Payment Gateway Platform for State Tax Collection System",
        "issuer": "Government of Maharashtra",
        "category": "Payment Gateway",
        "status": "open",
        "published_date": "2026-03-20",
        "deadline": "2026-04-30",
        "budget_usd": 750_000,
        "description": (
            "Scalable payment gateway for collecting state taxes, utility bills, and "
            "government fees online. Expected transaction volume: 5 million per month."
        ),
        "requirements": [
            "Integration with GSTN and state finance systems",
            "Reconciliation & MIS reporting",
            "Support for bulk/batch payments",
            "Aadhaar-based authentication",
        ],
        "contact": "it-tender@maharashtra.gov.in",
    },
    {
        "id": "TND-004",
        "title": "Embedded Payment Gateway SDK for Banking Super-App",
        "issuer": "State Bank of India",
        "category": "Payment Gateway",
        "status": "upcoming",
        "published_date": "2026-04-20",
        "deadline": "2026-06-10",
        "budget_usd": 1_200_000,
        "description": (
            "Development and licensing of a white-label embedded payment SDK to be "
            "integrated into SBI's super-app, enabling seamless merchant payments, "
            "P2P transfers, and EMI collection."
        ),
        "requirements": [
            "iOS & Android native SDK",
            "Tokenisation & secure element support",
            "UPI 2.0 mandate & recurring payments",
            "Sub-500ms transaction latency",
        ],
        "contact": "digitalprocurement@sbi.co.in",
    },
    {
        "id": "TND-005",
        "title": "Cross-Border Payment Gateway for Export Promotion Council",
        "issuer": "Export Promotion Council of India",
        "category": "Payment Gateway",
        "status": "open",
        "published_date": "2026-03-28",
        "deadline": "2026-05-05",
        "budget_usd": 400_000,
        "description": (
            "International payment gateway enabling Indian exporters to accept payments "
            "from 100+ countries, with automatic currency conversion and regulatory "
            "compliance (FEMA, RBI guidelines)."
        ),
        "requirements": [
            "SWIFT, SEPA, and ACH support",
            "Automated RBI reporting",
            "Chargeback dispute resolution",
            "Multi-lingual checkout",
        ],
        "contact": "finance@epcindia.gov.in",
    },
    {
        "id": "TND-006",
        "title": "Healthcare Payment Gateway for AYUSHMAN BHARAT Digital Mission",
        "issuer": "National Health Authority",
        "category": "Payment Gateway",
        "status": "closed",
        "published_date": "2026-02-01",
        "deadline": "2026-03-15",
        "budget_usd": 600_000,
        "description": (
            "Payment processing infrastructure for ABDM-linked health facilities, "
            "supporting insurance claim settlements, co-pay collection, and pharmacy "
            "payments across 50,000+ empanelled hospitals."
        ),
        "requirements": [
            "HL7 FHIR API integration",
            "Insurance TPAs settlement",
            "Zero-downtime during upgrades",
            "HIPAA-equivalent data privacy",
        ],
        "contact": "procurement@nha.gov.in",
    },
    {
        "id": "TND-007",
        "title": "Smart City Payment Gateway for Unified Civic Services",
        "issuer": "Smart Cities Mission – Pune",
        "category": "Payment Gateway",
        "status": "open",
        "published_date": "2026-04-10",
        "deadline": "2026-06-01",
        "budget_usd": 350_000,
        "description": (
            "Single payment gateway aggregating property tax, water bills, parking fees, "
            "transit passes, and permits for Pune Smart City residents."
        ),
        "requirements": [
            "One-click recurring bill payments",
            "Multilingual UI (Marathi, Hindi, English)",
            "API-first architecture",
            "Aadhaar & DigiLocker integration",
        ],
        "contact": "tenders@punesmartcity.in",
    },
    {
        "id": "TND-008",
        "title": "Rural Microfinance Payment Gateway for NABARD",
        "issuer": "National Bank for Agriculture and Rural Development",
        "category": "Payment Gateway",
        "status": "upcoming",
        "published_date": "2026-04-18",
        "deadline": "2026-06-20",
        "budget_usd": 280_000,
        "description": (
            "Low-cost, low-bandwidth payment gateway for rural microfinance institutions, "
            "supporting feature-phone-based USSD payments, assisted mode, and offline-first "
            "architecture for areas with intermittent connectivity."
        ),
        "requirements": [
            "USSD & IVR payment support",
            "Offline transaction sync",
            "Biometric authentication at BCs",
            "RBI NBFC compliance",
        ],
        "contact": "it@nabard.org",
    },
    {
        "id": "TND-009",
        "title": "Defence Procurement Payment Gateway – Classified Portal",
        "issuer": "Ministry of Defence",
        "category": "Payment Gateway",
        "status": "open",
        "published_date": "2026-04-02",
        "deadline": "2026-05-20",
        "budget_usd": 900_000,
        "description": (
            "High-security payment gateway for the Defence Procurement Portal, handling "
            "vendor advance payments, milestone-based disbursements, and foreign vendor "
            "payments under IDDM/MAKE categories."
        ),
        "requirements": [
            "End-to-end encryption (AES-256)",
            "Hardware Security Module (HSM) integration",
            "Audit trail & non-repudiation",
            "Integration with PFMS/CGA systems",
        ],
        "contact": "depprocurement@mod.gov.in",
    },
    {
        "id": "TND-010",
        "title": "EdTech Payment Gateway for National Education Portal",
        "issuer": "Ministry of Education",
        "category": "Payment Gateway",
        "status": "open",
        "published_date": "2026-04-08",
        "deadline": "2026-05-25",
        "budget_usd": 320_000,
        "description": (
            "Payment gateway for the National Education Portal covering admission fees, "
            "scholarship disbursements, examination fees, and course purchases across "
            "central universities and IITs/NITs."
        ),
        "requirements": [
            "Scholarship direct-benefit-transfer (DBT) support",
            "Fee waiver & concession workflows",
            "Bulk payment import via Excel/CSV",
            "Student-facing refund portal",
        ],
        "contact": "procurement@education.gov.in",
    },
]

# ---------------------------------------------------------------------------
# Tool implementations
# ---------------------------------------------------------------------------

def list_tenders(
    status: str | None = None,
    min_budget: float | None = None,
    max_budget: float | None = None,
    keyword: str | None = None,
    deadline_before: str | None = None,
    deadline_after: str | None = None,
) -> list[dict]:
    """Return tenders matching the supplied filters."""
    results = list(TENDERS)

    if status:
        results = [t for t in results if t["status"] == status.lower()]

    if min_budget is not None:
        results = [t for t in results if t["budget_usd"] >= min_budget]

    if max_budget is not None:
        results = [t for t in results if t["budget_usd"] <= max_budget]

    if keyword:
        kw = keyword.lower()
        results = [
            t for t in results
            if kw in t["title"].lower()
            or kw in t["description"].lower()
            or kw in t["issuer"].lower()
            or any(kw in r.lower() for r in t["requirements"])
        ]

    if deadline_before:
        results = [t for t in results if t["deadline"] <= deadline_before]

    if deadline_after:
        results = [t for t in results if t["deadline"] >= deadline_after]

    # Return lightweight summaries
    return [
        {
            "id": t["id"],
            "title": t["title"],
            "issuer": t["issuer"],
            "status": t["status"],
            "deadline": t["deadline"],
            "budget_usd": t["budget_usd"],
        }
        for t in results
    ]


def get_tender_details(tender_id: str) -> dict | None:
    """Return full details for a single tender by ID."""
    for t in TENDERS:
        if t["id"].upper() == tender_id.upper():
            return t
    return {"error": f"Tender '{tender_id}' not found."}


def get_statistics() -> dict:
    """Return aggregate statistics about the tender dataset."""
    total = len(TENDERS)
    by_status: dict[str, int] = {}
    for t in TENDERS:
        by_status[t["status"]] = by_status.get(t["status"], 0) + 1

    budgets = [t["budget_usd"] for t in TENDERS]
    today = date.today().isoformat()
    closing_soon = [
        t for t in TENDERS
        if t["status"] == "open" and t["deadline"] <= today[:8] + "31"
    ]

    return {
        "total_tenders": total,
        "by_status": by_status,
        "total_budget_usd": sum(budgets),
        "average_budget_usd": round(sum(budgets) / total, 2),
        "highest_budget_usd": max(budgets),
        "lowest_budget_usd": min(budgets),
        "open_count": by_status.get("open", 0),
        "upcoming_count": by_status.get("upcoming", 0),
        "closed_count": by_status.get("closed", 0),
    }


# ---------------------------------------------------------------------------
# Tool definitions for Claude
# ---------------------------------------------------------------------------

TOOLS: list[dict] = [
    {
        "name": "list_tenders",
        "description": (
            "List payment gateway tenders with optional filters. "
            "Returns lightweight summaries (id, title, issuer, status, deadline, budget)."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "status": {
                    "type": "string",
                    "enum": ["open", "upcoming", "closed"],
                    "description": "Filter by tender status.",
                },
                "min_budget": {
                    "type": "number",
                    "description": "Minimum budget in USD.",
                },
                "max_budget": {
                    "type": "number",
                    "description": "Maximum budget in USD.",
                },
                "keyword": {
                    "type": "string",
                    "description": "Keyword to search in title, description, issuer, and requirements.",
                },
                "deadline_before": {
                    "type": "string",
                    "description": "ISO date (YYYY-MM-DD). Return tenders with deadline on or before this date.",
                },
                "deadline_after": {
                    "type": "string",
                    "description": "ISO date (YYYY-MM-DD). Return tenders with deadline on or after this date.",
                },
            },
            "required": [],
        },
    },
    {
        "name": "get_tender_details",
        "description": "Retrieve full details of a specific tender by its ID (e.g. TND-001).",
        "input_schema": {
            "type": "object",
            "properties": {
                "tender_id": {
                    "type": "string",
                    "description": "The unique tender identifier, e.g. TND-001.",
                }
            },
            "required": ["tender_id"],
        },
    },
    {
        "name": "get_statistics",
        "description": "Return aggregate statistics about the payment gateway tender dataset.",
        "input_schema": {
            "type": "object",
            "properties": {},
            "required": [],
        },
    },
]

# ---------------------------------------------------------------------------
# Tool dispatcher
# ---------------------------------------------------------------------------

def dispatch_tool(name: str, inputs: dict) -> str:
    if name == "list_tenders":
        result = list_tenders(**inputs)
    elif name == "get_tender_details":
        result = get_tender_details(**inputs)
    elif name == "get_statistics":
        result = get_statistics()
    else:
        result = {"error": f"Unknown tool: {name}"}
    return json.dumps(result, indent=2)


# ---------------------------------------------------------------------------
# Agent loop
# ---------------------------------------------------------------------------

def run_agent(user_query: str) -> str:
    """Run the payment gateway tenders agent for a single query."""
    client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

    system_prompt = (
        "You are a Payment Gateway Tenders Agent. Your job is to help users discover, "
        "search, and understand tenders related to payment gateway services. "
        "You have access to a live dataset of payment gateway tenders. "
        "Always use the available tools to fetch data before answering. "
        "Present results in a clear, structured format with key details highlighted. "
        "When listing multiple tenders, use a table or numbered list. "
        "Always mention the deadline and budget prominently."
    )

    messages: list[dict] = [{"role": "user", "content": user_query}]

    while True:
        response = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=4096,
            system=system_prompt,
            tools=TOOLS,
            messages=messages,
        )

        # Append assistant turn
        messages.append({"role": "assistant", "content": response.content})

        if response.stop_reason == "end_turn":
            # Extract final text response
            for block in response.content:
                if hasattr(block, "text"):
                    return block.text
            return ""

        if response.stop_reason == "tool_use":
            tool_results = []
            for block in response.content:
                if block.type == "tool_use":
                    output = dispatch_tool(block.name, block.input)
                    tool_results.append(
                        {
                            "type": "tool_result",
                            "tool_use_id": block.id,
                            "content": output,
                        }
                    )

            messages.append({"role": "user", "content": tool_results})
        else:
            break

    return "Agent stopped unexpectedly."


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

EXAMPLE_QUERIES = [
    "List all open payment gateway tenders",
    "Show me tenders with budget over $500,000",
    "Find tenders closing before May 31, 2026",
    "Give me statistics about all tenders",
    "Show full details for TND-004",
    "Are there any upcoming tenders?",
]


def main() -> None:
    print("=" * 65)
    print("  Payment Gateway Tenders Agent")
    print("=" * 65)
    print("Type your query or choose an example (q to quit):\n")

    for i, q in enumerate(EXAMPLE_QUERIES, 1):
        print(f"  [{i}] {q}")

    print()

    while True:
        raw = input("You: ").strip()
        if not raw:
            continue
        if raw.lower() in {"q", "quit", "exit"}:
            print("Goodbye.")
            break

        # Allow selecting example by number
        if raw.isdigit():
            idx = int(raw) - 1
            if 0 <= idx < len(EXAMPLE_QUERIES):
                raw = EXAMPLE_QUERIES[idx]
                print(f"Running: {raw}\n")

        print("\nAgent: (thinking...)\n")
        answer = run_agent(raw)
        print(f"Agent:\n{answer}\n")
        print("-" * 65)


if __name__ == "__main__":
    main()
