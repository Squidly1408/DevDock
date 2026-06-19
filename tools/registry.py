"""Tool registry — a central lookup table of all tool classes."""

from __future__ import annotations
from tools.base_tool import BaseTool


class ToolRegistry:
    def __init__(self):
        self._tools: dict[str, type[BaseTool]] = {}  # tool_id → class

    def register(self, tool_cls: type[BaseTool]):
        tid = tool_cls.__name__.lower()
        self._tools[tid] = tool_cls

    def register_many(self, classes: list[type[BaseTool]]):
        for cls in classes:
            self.register(cls)

    def get_tool(self, tool_id: str) -> type[BaseTool] | None:
        return self._tools.get(tool_id)

    def get_all_tools(self) -> list[type[BaseTool]]:
        return list(self._tools.values())

    def get_tools_by_category(self, category: str) -> list[type[BaseTool]]:
        return [t for t in self._tools.values() if t.category == category]

    def search_tools(self, query: str) -> list[type[BaseTool]]:
        q = query.lower()
        results = []
        for tool in self._tools.values():
            if (q in tool.name.lower()
                    or q in tool.description.lower()
                    or any(q in tag.lower() for tag in getattr(tool, "tags", []))):
                results.append(tool)
        return results
