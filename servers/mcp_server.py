#!/usr/bin/env python3
"""49 MCP server: JSON-RPC 2.0 over stdio (MCP protocol 2024-11-05 shape), stdlib only.
Tool: check_claim {claim, source} -> checker_v3.check result as text content.
Run: python3 mcp_server.py   (speaks newline-delimited JSON-RPC on stdin/stdout)"""
import json, os, sys
sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")))
from checker_v3 import check

TOOLS = [{
    "name": "check_claim",
    "description": "核查一条论文结论是否被所给原文支持（本地规则判定 checker_v3，不调大模型）。"
                   "返回四分类判定（支持/部分支持/对不上/证据不足）、归因、证据句与检查链。",
    "inputSchema": {"type": "object",
                    "properties": {"claim": {"type": "string", "description": "要核查的结论句"},
                                   "source": {"type": "string", "description": "原文（摘要或段落）"}},
                    "required": ["claim", "source"]}}]

def handle(msg):
    method, mid = msg.get("method"), msg.get("id")
    if method == "initialize":
        return {"jsonrpc": "2.0", "id": mid, "result": {
            "protocolVersion": msg.get("params", {}).get("protocolVersion", "2024-11-05"),
            "capabilities": {"tools": {}},
            "serverInfo": {"name": "paper-claim-checker", "version": "v3"}}}
    if method == "notifications/initialized":
        return None
    if method == "ping":
        return {"jsonrpc": "2.0", "id": mid, "result": {}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": mid, "result": {"tools": TOOLS}}
    if method == "tools/call":
        p = msg.get("params", {})
        if p.get("name") != "check_claim":
            return {"jsonrpc": "2.0", "id": mid,
                    "error": {"code": -32602, "message": f"unknown tool {p.get('name')}"}}
        a = p.get("arguments", {})
        if not a.get("claim") or not a.get("source"):
            return {"jsonrpc": "2.0", "id": mid, "result": {
                "content": [{"type": "text", "text": "claim and source are required"}], "isError": True}}
        result = check(a["claim"], a["source"])
        return {"jsonrpc": "2.0", "id": mid, "result": {
            "content": [{"type": "text", "text": json.dumps(result, ensure_ascii=False)}],
            "isError": False}}
    if mid is None:
        return None
    return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": f"method not found: {method}"}}

if __name__ == "__main__":
    for line in sys.stdin:
        line = line.strip()
        if not line: continue
        try:
            resp = handle(json.loads(line))
        except Exception as e:
            resp = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": str(e)}}
        if resp is not None:
            sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n"); sys.stdout.flush()
