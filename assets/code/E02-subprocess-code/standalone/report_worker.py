import json, sys
data = json.load(sys.stdin)
if not isinstance(data, list) or not all(
    type(n) is int for n in data
):
    print("invalid report", file=sys.stderr)
    sys.exit(7)
print(json.dumps({
    "count": len(data), "sum": sum(data)
}))
