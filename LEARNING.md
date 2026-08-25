# Learning notes

Just keeping a log of what I learned building this, mostly for myself.

## What this project is

An MCP server that exposes a task manager as tools an AI can call. Wanted to actually understand how MCP works instead of just reading about it, so I kept the scope small on purpose: 6 tools, one JSON file for storage, no frontend, no database. Add, list, complete, delete, search, update. That's it.

## What broke

The `mcp[cli]` package I installed doesn't have `mcp.server.fastmcp` anymore, which is what most tutorials and older examples use. It threw `ModuleNotFoundError: No module named 'mcp.server.fastmcp'` the first time I ran the tests. Turns out the SDK moved the server class to `mcp.server.mcpserver.MCPServer` in the version I had installed. Swapped `FastMCP` for `MCPServer` and it worked. Lesson: always check what's actually installed in your venv instead of copying an import from an old blog post or example.

Also had `update_task` overwrite fields with empty strings the first time I wrote it, so calling it with just a new title would wipe out the priority. Fixed it by only touching a field if the caller actually passed something non-empty for it.

## What I learned / discovered

- The `@mcp.tool()` decorator just registers the function and returns it unchanged, so I could unit test the tool functions directly with pytest instead of spinning up a server or a fake client. Made testing a lot simpler than I expected.
- MCP tool descriptions come from the docstring and the type hints on the function signature, not from a separate schema I have to hand-write. That was the part that clicked for me on why MCP is nice for this - the AI can figure out what arguments a tool needs just from normal Python typing.
- The MCP Inspector (`uv run mcp dev server.py`) is genuinely useful for poking at tools one by one before wiring up a real AI host. Caught the empty-title bug in add_task there before I even wrote the test for it.
- Keeping task storage as a flat JSON list was enough. Kept wanting to reach for sqlite but a to-do list with a handful of fields doesn't need it.

## Scope decisions

Stuck to the 6 tools from the plan and didn't add a separate `filter_tasks` tool even though "show my high priority tasks" was one of the example requests - the AI can just call `list_tasks` and filter the text itself, so a 7th tool would've been redundant. Also skipped login, a frontend, and any deployment stuff. This was about understanding the AI-to-tool flow, not shipping a product.
