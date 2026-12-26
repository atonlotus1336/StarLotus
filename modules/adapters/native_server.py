"""Project-bound read-only MCP tools. The host chooses one existing, trusted snapshot."""
import argparse
from contextlib import closing
import json
from pathlib import Path
import sys

MODULES = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(MODULES / "marm"), str(MODULES / "worker-transport/worker_port")]
from index import Index
from mcp import Server


def tool(name, description, **properties):
    return {"name": name, "description": description,
            "inputSchema": {"type": "object", "properties": properties, "required": list(properties),
                            "additionalProperties": False}}


class KnowledgeServer(Server):
    name = "starlotus-knowledge"

    def __init__(self, database, project):
        super().__init__(database, project)
        self.index = Index(database, project)

    def tools(self):
        string = {"type": "string"}
        return [tool("star_status", "Check the attached snapshot and count active records."),
                tool("star_search", "Search project sources with BM25 and return citations.", query=string),
                tool("star_path", "Follow an ordered list of directed predicates and return evidence.",
                     start=string, predicates={"type": "array", "items": string, "minItems": 1, "maxItems": 12})]

    def invoke(self, name, arguments):
        if name == "star_status" and not arguments:
            with closing(self.index.open()) as db:
                count, = db.execute("SELECT count(*) FROM docs").fetchone()
                return {"project": self.index.project, "records": count, "read_only": True}
        if name == "star_search":
            return self.index.search(**arguments)
        if name == "star_path":
            return self.index.path_to(**arguments)
        raise ValueError("unsupported operation")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", required=True)
    parser.add_argument("--project", required=True)
    parser.add_argument("--tool", choices=["star_status", "star_search", "star_path"])
    parser.add_argument("--context", action="store_true", help="Choose evidence for one prompt on stdin")
    args = parser.parse_args()
    server = KnowledgeServer(args.database, args.project)
    if args.context:
        from context import contextualize
        result = contextualize(server.index, sys.stdin.buffer.read(16385).decode("utf8"))
        print(json.dumps(result))
    elif args.tool:
        payload = json.loads(sys.stdin.buffer.read(65537))
        print(json.dumps(server.invoke(args.tool, payload)))
    else:
        server.serve(sys.stdin.buffer, sys.stdout.buffer)
