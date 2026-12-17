"""Official MCP SDK stdio server. No model, network listener or arbitrary commands."""

from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
from pathlib import Path

from cleantext_studio import __version__
from cleantext_studio.automation.contracts import (
    MAX_TEXT,
    Clean,
    Convert,
    Failure,
    Inspect,
    Rejected,
    Report,
)
from cleantext_studio.automation.files import Access
from cleantext_studio.automation.service import commit, process

TOOLS: dict[str, type[Inspect]] = {
    "clean_document": Clean,
    "inspect_document": Inspect,
    "convert_document": Convert,
}


async def serve(access: Access) -> None:
    import anyio
    import anyio.to_process
    from mcp import MCPError, stdio_server, types
    from mcp.server.context import ServerRequestContext
    from mcp.server.lowlevel import Server
    from pydantic import ValidationError

    slots = anyio.CapacityLimiter(2)
    tools = [
        types.Tool(
            name=name,
            description=model.__doc__,
            input_schema=model.model_json_schema(),
            output_schema=Report.model_json_schema(),
            annotations=types.ToolAnnotations(
                read_only_hint=model is Inspect,
                destructive_hint=False,
                open_world_hint=False,
                idempotent_hint=model is Inspect,
            ),
        )
        for name, model in TOOLS.items()
    ]

    async def list_tools(
        ctx: ServerRequestContext, params: types.PaginatedRequestParams | None
    ) -> types.ListToolsResult:
        return types.ListToolsResult(tools=tools)

    async def execute(ctx: ServerRequestContext, request: Inspect) -> Report:
        try:
            slots.acquire_nowait()
        except anyio.WouldBlock as exc:
            raise Rejected("busy", "Both workers are occupied. Retry later.") from exc
        try:
            await ctx.session.report_progress(0, 2, "Processing document")
            with (
                anyio.fail_after(60),
                tempfile.TemporaryDirectory(prefix="cts-agent-") as directory,
            ):
                report, data = await anyio.to_process.run_sync(
                    process, request, access, Path(directory), cancellable=True
                )
            # A cancelled worker can never publish. Honour a pending cancellation before commit.
            await ctx.session.report_progress(1, 2, "Finalizing result")
            await anyio.lowlevel.checkpoint()
            return commit(report, data, access)
        finally:
            slots.release()

    async def call_tool(
        ctx: ServerRequestContext, params: types.CallToolRequestParams
    ) -> types.CallToolResult:
        model = TOOLS.get(params.name)
        if model is None:
            raise MCPError(types.INVALID_PARAMS, "Unknown CleanText tool.")
        result: Report | Failure
        try:
            arguments = params.arguments or {}
            text = arguments.get("text")
            if isinstance(text, str) and (len(text) > MAX_TEXT or len(text.encode()) > MAX_TEXT):
                raise Rejected("size_limit", "Inline document exceeds 2 MiB.")
            request = model.model_validate_json(json.dumps(arguments), strict=True)
            result = await execute(ctx, request)
        except ValidationError:
            result = Failure(
                code="invalid_argument",
                message="Use text or path exclusively and check the input schema.",
            )
        except Rejected as exc:
            result = exc.error
        except TimeoutError:
            result = Failure(code="timeout", message="Job exceeded 60 seconds.")
        except Exception:
            result = Failure(code="worker_failed", message="Local worker unavailable.")
        return types.CallToolResult(
            is_error=not result.ok,
            structured_content=result.model_dump(mode="json", exclude_none=True),
            content=[types.TextContent(text=result.model_dump_json(exclude_none=True))],
        )

    server = Server(
        "cleantext-studio",
        version=__version__,
        instructions=(
            "Supply text or a filename in the granted directory. Use a unique output filename."
            if access.root
            else "Inline text only. File access is disabled."
        ),
        on_list_tools=list_tools,
        on_call_tool=call_tool,
    )
    async with stdio_server() as (reader, writer):
        await server.run(reader, writer, server.create_initialization_options())


def main() -> int:
    parser = argparse.ArgumentParser(prog="cts-mcp", description=__doc__)
    parser.add_argument(
        "--root", type=Path, help="Grant read/create access to document names in this directory."
    )
    args = parser.parse_args()
    if args.root is not None and not args.root.is_dir():
        parser.error("--root must be an existing directory.")
    access = Access(root=args.root.resolve(strict=True) if args.root else None)
    try:
        import anyio

        # Do not put a client's working directory on subprocess module search paths.
        os.environ["PYTHONSAFEPATH"] = "1"
        anyio.run(serve, access)
    except ModuleNotFoundError:
        print("Install CleanText Studio with the [mcp] extra.", file=sys.stderr)
        return 2
    except KeyboardInterrupt:
        return 130
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
