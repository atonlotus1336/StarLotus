"""Build a private, script-free operations snapshot from integration reports."""
import argparse
from html import escape
import json
from pathlib import Path


def render(reports):
    if not reports:
        raise ValueError("Provide at least one check report")
    rows, history = [], []
    for report in reports:
        status = report.get("status")
        if status not in ("PASS", "BLOCKED"):
            raise ValueError("Use a completed installation or verification report")
        checks = report.get("integration_checks", {})
        if status == "PASS" and checks.get("scope") != "local":
            raise ValueError("Run installer/integrate.py --verify first")
        elapsed = sum(x["ms"] for x in checks.get("probes", {}).values())
        history.append((checks.get("time", "unknown"), status, len(checks.get("probes", {})),
                        str(elapsed) + " ms"))
    for host, detail in checks.get("hosts", {}).items():
        for name, entry in detail["parts"].items():
            probe = checks["probes"].get(name, {})
            rows.append((host, name, entry["mode"], entry["result"],
                         str(probe["ms"]) + " ms" if probe else "—",
                         entry["connection"]))
    def table(headers, values):
        head = "".join("<th>" + escape(label) + "</th>" for label in headers)
        body = "".join("<tr>" + "".join("<td>" + escape(str(value)) + "</td>"
                       for value in row) + "</tr>" for row in values)
        return "<div><table><thead><tr>" + head + "</tr></thead><tbody>" + body + "</tbody></table></div>"
    color = "#136856" if status == "PASS" else "#982e22"
    return """<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none';style-src 'unsafe-inline'">
<title>StarLotus operations</title>
<style>body{margin:auto;max-width:1080px;padding:4vw;font:16px/1.5 system-ui;color:#192739;background:#f3f6f8}
div{overflow:auto}table{width:100%;border-collapse:collapse;background:white}
th,td{padding:10px 14px;text-align:left;border-bottom:1px solid #d9e0e7}
th{background:#223850;color:#fff}h1{font-size:clamp(26px,5vw,42px);line-height:1.15}h2{margin-top:2rem}
strong{padding:5px 12px;border-radius:16px;background:white}</style><main>
<small>STARLOTUS &nbsp; / &nbsp; OPERATIONS</small><h1>Project integration</h1>""" + (
        f'<strong style="color:{color}">{status}</strong> &nbsp; Local verification only'
        '<p>Latest report listed last. Timings measure isolated tool checks. '
        'Use a fresh agent session to confirm the guidance code before relying on a connection.</p>'
        + table(["Checked", "Result", "Probes", "Total probe time"], history)
        + '<h2>Current selection</h2>'
        + (table(["Host", "Part", "Mode", "Check", "Time", "Integration"], rows)
           if rows else '<p>No verified selection. Inspect the local report before continuing.</p>')
        + '</main></html>')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reports", type=Path, nargs="*")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        assert "BLOCKED" in render([{"status": "BLOCKED"}])
        try:
            render([{"status": "PASS"}])
        except ValueError:
            print("PASS")
            return
        raise AssertionError("Unverified status accepted")
    if not args.output or args.output.suffix.lower() != ".html":
        parser.error("Choose a new .html file")
    page = render([json.loads(p.read_bytes()) for p in args.reports])
    with args.output.open("x", encoding="utf-8") as stream:
        stream.write(page)


if __name__ == "__main__":
    main()
