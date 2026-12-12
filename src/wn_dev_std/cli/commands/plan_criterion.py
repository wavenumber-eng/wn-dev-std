"""`plan criterion` command."""

from __future__ import annotations

import argparse
import json
from typing import cast

from wn_dev_std.cli.commands.plan_common import (
    add_format_argument,
    add_root_argument,
    context_from_args,
    find_plan,
    output_format,
    print_catalog_failures,
    string_attr,
)
from wn_dev_std.cli.types import SubparserRegistry
from wn_dev_std.plan_hygiene import PLAN_EXIT_CRITERION_STATUSES, PlanExitCriterionRecord
from wn_dev_std.plan_mutation import PlanMutationError, set_plan_exit_criterion_status


def register(subparsers: SubparserRegistry) -> None:
    """Register the subcommand."""
    parser = subparsers.add_parser(
        "criterion",
        help="List and update plan exit criteria",
        description=(
            "List and update plan exit criteria. A criterion with the same id as a step "
            "follows that step: it is met when the step is done."
        ),
    )
    criterion_parsers = parser.add_subparsers(
        dest="criterion_command",
        metavar="<criterion-command>",
    )
    _register_list(criterion_parsers)
    _register_status(criterion_parsers)
    parser.set_defaults(handler=run_help, parser=parser)


def _register_list(subparsers: SubparserRegistry) -> None:
    parser = subparsers.add_parser(
        "list",
        help="List exit criteria",
        description="List the exit criteria of a compliant plan.",
    )
    parser.add_argument("plan_id", help="Plan id whose exit criteria should be listed")
    add_root_argument(parser)
    add_format_argument(parser)
    parser.set_defaults(handler=run_list)


def _register_status(subparsers: SubparserRegistry) -> None:
    parser = subparsers.add_parser(
        "status",
        help="Set an exit criterion status",
        description=(
            "Set an exit criterion status. When this finishes the plan, the plan moves "
            "to pending and the command prints the close command."
        ),
    )
    parser.add_argument("plan_id", help="Plan id to update")
    parser.add_argument("criterion_id", help="Exit criterion id to update")
    parser.add_argument(
        "status",
        choices=PLAN_EXIT_CRITERION_STATUSES,
        help="New exit criterion status",
    )
    add_root_argument(parser)
    parser.set_defaults(handler=run_status)


def run_help(args: argparse.Namespace) -> int:
    """Print command help when no subcommand is selected."""
    parser = cast(argparse.ArgumentParser, args.parser)
    parser.print_help()
    return 0


def run_list(args: argparse.Namespace) -> int:
    """Run `plan criterion list`."""
    context = context_from_args(args)
    if print_catalog_failures(context):
        return 1
    plan_id = string_attr(args, "plan_id")
    plan = find_plan(context.catalog, plan_id)
    if plan is None:
        print(f"plan not found: {plan_id}")
        return 1
    if output_format(args) == "json":
        payload = _criterion_list_payload(plan_id, plan.exit_criteria)
        print(json.dumps(payload, indent=2, sort_keys=True))
        return 0
    print(_format_criterion_list_text(plan_id, plan.exit_criteria))
    return 0


def run_status(args: argparse.Namespace) -> int:
    """Run `plan criterion status`."""
    context = context_from_args(args)
    if print_catalog_failures(context):
        return 1
    try:
        result = set_plan_exit_criterion_status(
            context,
            string_attr(args, "plan_id"),
            string_attr(args, "criterion_id"),
            string_attr(args, "status"),
        )
    except PlanMutationError as exc:
        print(str(exc))
        return 1
    print(f"{result.detail}: {result.path}")
    return 0


def _criterion_list_payload(
    plan_id: str,
    criteria: tuple[PlanExitCriterionRecord, ...],
) -> dict[str, object]:
    return {
        "plan_id": plan_id,
        "exit_criteria": [
            {"id": item.criterion_id, "title": item.title, "status": item.status}
            for item in criteria
        ],
    }


def _format_criterion_list_text(
    plan_id: str,
    criteria: tuple[PlanExitCriterionRecord, ...],
) -> str:
    if not criteria:
        return f"No exit criteria found for plan {plan_id}"
    lines = [f"Exit criteria for {plan_id}:"]
    lines.extend(f"- {item.criterion_id} [{item.status}] {item.title}" for item in criteria)
    return "\n".join(lines)
