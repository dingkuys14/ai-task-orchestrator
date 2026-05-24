#!/usr/bin/env python3
"""CLI interface for the Task Orchestrator."""
import asyncio
import argparse
import json
from rich.console import Console
from rich.table import Table
from rich.panel import Panel

from .main import TaskOrchestrator

console = Console()


async def run(args):
    orchestrator = TaskOrchestrator(
        llm_provider=args.provider,
        max_parallel_agents=args.parallel,
    )

    try:
        console.print(Panel(f"[bold]Task:[/bold] {args.task}", title="AI Task Orchestrator"))
        result = await orchestrator.execute(
            task=args.task,
            context={"language": args.lang, "framework": args.framework},
        )

        # Results table
        table = Table(title="Execution Results")
        table.add_column("Agent", style="cyan")
        table.add_column("Status", style="green")
        table.add_column("Tokens", justify="right")

        for st in result.sub_task_results:
            table.add_row(
                st["agent"],
                st["status"],
                str(st["tokens"]),
            )

        console.print(table)
        console.print(f"\n[bold green]Summary:[/bold green] {result.summary}")
        console.print(f"[bold]Total tokens:[/bold] {result.total_tokens}")
        console.print(f"[bold]Time:[/bold] {result.execution_time_seconds}s")

        if args.output:
            with open(args.output, "w") as f:
                json.dump(result.model_dump(), f, indent=2, default=str)
            console.print(f"\nResults saved to {args.output}")

    finally:
        await orchestrator.close()


def main():
    parser = argparse.ArgumentParser(description="AI Multi-Agent Task Orchestrator")
    parser.add_argument("--task", "-t", required=True, help="Task description")
    parser.add_argument("--lang", "-l", default="python", help="Target language")
    parser.add_argument("--framework", "-f", default="", help="Target framework")
    parser.add_argument("--provider", "-p", default="mimo", help="LLM provider")
    parser.add_argument("--parallel", type=int, default=4, help="Max parallel agents")
    parser.add_argument("--output", "-o", help="Save results to JSON file")

    args = parser.parse_args()
    asyncio.run(run(args))


if __name__ == "__main__":
    main()
