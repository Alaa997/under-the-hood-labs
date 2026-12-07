"""
Multi-Agent Digital Assembly Line (A2A Orchestrator Pattern)
EP-03 Lead Magnet: Typed JSON handoffs + bounded Reviewer->Coder retry loop + token budget cap.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class AgentCard:
    """A2A capability advertisement published by each specialized agent."""

    name: str
    role: str
    input_schema: str
    output_schema: str


@dataclass
class TaskArtifact:
    """Typed JSON-like handoff passed down the Digital Assembly Line."""

    task_id: str
    payload: dict[str, Any]
    tokens_used: int = 0


@dataclass
class OrchestratorBudget:
    """Hard guardrails preventing infinite Reviewer <-> Coder loops."""

    max_retries: int = 3
    max_total_tokens: int = 40_000
    tokens_spent: int = 0
    history: list[str] = field(default_factory=list)

    def charge(self, tokens: int, stage: str) -> None:
        self.tokens_spent += tokens
        self.history.append(f"{stage}:{tokens}tok")
        if self.tokens_spent > self.max_total_tokens:
            raise RuntimeError(
                f"Token budget exceeded ({self.tokens_spent} > {self.max_total_tokens})"
            )


def run_digital_assembly_line(ticket: str, budget: OrchestratorBudget | None = None) -> dict[str, Any]:
    """Execute Planner -> Researcher -> Coder <-> Reviewer with bounded retries."""
    guard = budget or OrchestratorBudget()

    # 1. Planner Agent decomposes ticket into scoped subtasks
    plan = TaskArtifact(
        task_id="T-101",
        payload={"ticket": ticket, "files_needed": ["auth/session.py", "tests/test_auth.py"]},
        tokens_used=650,
    )
    guard.charge(plan.tokens_used, "Planner")

    # 2. Researcher Agent extracts ONLY relevant repo context (no context rot)
    context = TaskArtifact(
        task_id=plan.task_id,
        payload={"snippets": ["def verify_token(tok): ..."], "constraints": ["no-new-deps"]},
        tokens_used=1_400,
    )
    guard.charge(context.tokens_used, "Researcher")

    # 3. Coder <-> Reviewer bounded feedback loop
    feedback: str | None = None
    for attempt in range(1, guard.max_retries + 1):
        patch = TaskArtifact(
            task_id=plan.task_id,
            payload={"diff": f"fix attempt #{attempt}", "addressed": feedback},
            tokens_used=1_800,
        )
        guard.charge(patch.tokens_used, f"Coder#{attempt}")

        tests_passed = attempt >= 2  # Simulated test verification pass on retry #2
        guard.charge(500, f"Reviewer#{attempt}")
        if tests_passed:
            return {
                "status": "GREEN_VERIFIED",
                "attempts": attempt,
                "tokens_spent": guard.tokens_spent,
                "trace": guard.history,
                "patch": patch.payload,
            }
        feedback = "AssertionError: expired token must return 401"

    return {"status": "ESCALATED_TO_HUMAN", "attempts": guard.max_retries, "tokens_spent": guard.tokens_spent}


if __name__ == "__main__":
    print(run_digital_assembly_line("Fix expired JWT 500 error in verify_token"))
