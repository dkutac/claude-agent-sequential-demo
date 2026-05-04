"""Sequential 3-agent workflow demo using the Claude Agent SDK.

Agents:
1. Planner: creates workflow-output/spec.md
2. Builder: creates workflow-output/app.py from the spec
3. Reviewer: creates workflow-output/test_app.py, runs tests, and writes review.md
"""

from __future__ import annotations

import asyncio
from pathlib import Path

from dotenv import load_dotenv
from claude_agent_sdk import AssistantMessage, ClaudeAgentOptions, ResultMessage, query

ROOT = Path(__file__).parent.resolve()
OUT = ROOT / "workflow-output"


def print_message(agent_name: str, message: object) -> None:
    """Print a compact human-readable stream from SDK messages."""
    if isinstance(message, AssistantMessage):
        for block in message.content:
            if hasattr(block, "text"):
                text = getattr(block, "text")
                if text:
                    print(f"[{agent_name}] {text}")
            elif hasattr(block, "name"):
                print(f"[{agent_name}] tool: {getattr(block, 'name')}")
    elif isinstance(message, ResultMessage):
        print(f"[{agent_name}] done: {message.subtype}")


async def run_agent(agent_name: str, system_prompt: str, task: str, allowed_tools: list[str]) -> None:
    """Run one Claude Agent SDK agent and stream its progress."""
    print(f"\n=== {agent_name} ===")

    options = ClaudeAgentOptions(
        cwd=str(ROOT),
        allowed_tools=allowed_tools,
        permission_mode="acceptEdits",
        system_prompt=system_prompt,
    )

    async for message in query(prompt=task, options=options):
        print_message(agent_name, message)


async def main() -> None:
    load_dotenv(ROOT / ".env")
    OUT.mkdir(exist_ok=True)

    await run_agent(
        agent_name="1-planner",
        system_prompt=(
            "You are a concise product planner. Produce clear, minimal specs. "
            "Only write files inside workflow-output/."
        ),
        task=(
            "Create workflow-output/spec.md for a tiny Python command-line todo app. "
            "The spec should include goal, commands, data model, edge cases, and acceptance criteria."
        ),
        allowed_tools=["Write"],
    )

    await run_agent(
        agent_name="2-builder",
        system_prompt=(
            "You are a careful Python developer. Implement only what the spec requests. "
            "Only read or write files inside workflow-output/."
        ),
        task=(
            "Read workflow-output/spec.md and implement the app in workflow-output/app.py. "
            "Keep it dependency-free and runnable with: python workflow-output/app.py --help"
        ),
        allowed_tools=["Read", "Write", "Edit"],
    )

    await run_agent(
        agent_name="3-reviewer",
        system_prompt=(
            "You are a pragmatic code reviewer and test writer. Prefer small, deterministic tests. "
            "Only read, write, edit, and run commands related to workflow-output/."
        ),
        task=(
            "Review workflow-output/app.py against workflow-output/spec.md. "
            "Create workflow-output/test_app.py using Python's standard library unittest. "
            "Run the tests with python -m unittest workflow-output/test_app.py. "
            "If tests fail because of app bugs, fix app.py and rerun. "
            "Finally write workflow-output/review.md summarizing what you checked and the final test result."
        ),
        allowed_tools=["Read", "Write", "Edit", "Bash"],
    )

    print("\nWorkflow complete. See workflow-output/ for generated files.")


if __name__ == "__main__":
    asyncio.run(main())
