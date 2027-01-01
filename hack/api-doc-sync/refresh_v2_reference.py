#!/usr/bin/env python3
"""Generate the interactive Swagger UI page of the v2 REST API.

Usage:
    refresh_v2_reference.py <b3>/docs/openapi/akp.rest.openapi.json [api.html]

Keeps the operations under /v2/ (the other paths are Connect-only), drops the
services in EXCLUDED_TAGS, prunes the component schemas nothing refers to any
more, and inlines the result in docs/platform/api/reference-v2/api.html. Prints
the operations per service, which the table in docs/platform/api/v2/overview.md
has to match.

The spec is OpenAPI 3.1, which Swagger UI renders from 5.0.0 on.
"""
import json
import os
import re
import sys

VERBS = ("get", "put", "post", "delete", "options", "head", "patch", "trace")
EXCLUDED_TAGS = {"akp.backup.v2.PlatformBackupService"}
REF_PREFIX = "#/components/schemas/"
SWAGGER_UI = "https://unpkg.com/swagger-ui-dist@5.17.14"
HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_HTML = os.path.join(HERE, "..", "..", "docs", "platform", "api", "reference-v2", "api.html")

DESCRIPTION = (
    "The v2 REST API of the KubeDB Platform, served under `/api/v2`. Every operation takes an access "
    "token in `Authorization: Bearer <token>`; session cookies and tokens in the URL are not accepted. "
    "Errors are `google.rpc.Status` JSON."
)

# Comments written for the server's developers, not for API users.
INTERNAL_TEXT = re.compile(r"\bdocs/[\w./-]+\.md|\.proto\b|\.go\b|\bac_[a-z]+|kubeconfig \(a raw|TrustConsole|KubePatch", re.I)

PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8"/>
  <meta name="viewport" content="width=device-width, initial-scale=1"/>
  <title>KubeDB Platform API v2 — API Reference</title>
  <link rel="stylesheet" href="%(ui)s/swagger-ui.css"/>
  <style>
    body { margin:0; background:#fafafa; }
    .topbar { background:#1b1b2f; color:#fff; padding:14px 22px; font:600 16px/1.3 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif; }
    .topbar small { display:block; font-weight:400; opacity:.7; font-size:12px; margin-top:3px; }
    .swagger-ui .topbar { display:none; }
  </style>
</head>
<body>
  <div class="topbar">KubeDB Platform — API v2 Reference
    <small>OpenAPI %(openapi)s &middot; generated from the KubeDB Platform API &middot; %(paths)d paths / %(ops)d operations</small>
  </div>
  <div id="swagger-ui"></div>
  <script src="%(ui)s/swagger-ui-bundle.js"></script>
  <script src="%(ui)s/swagger-ui-standalone-preset.js"></script>
  <script>
    window.__SPEC__ = %(spec)s;
    window.addEventListener("load", function () {
      window.ui = SwaggerUIBundle({
        spec: window.__SPEC__,
        dom_id: "#swagger-ui",
        deepLinking: true,
        docExpansion: "none",
        defaultModelsExpandDepth: 1,
        tagsSorter: "alpha",
        operationsSorter: "alpha",
        filter: true,
        tryItOutEnabled: false,
        presets: [SwaggerUIBundle.presets.apis, SwaggerUIStandalonePreset],
        layout: "BaseLayout"
      });
    });
  </script>
</body>
</html>
"""


def refs(node):
    if isinstance(node, dict):
        if isinstance(node.get("$ref"), str):
            yield node["$ref"]
        for v in node.values():
            yield from refs(v)
    elif isinstance(node, list):
        for v in node:
            yield from refs(v)


def dropInternalText(node):
    if isinstance(node, dict):
        if isinstance(node.get("description"), str) and INTERNAL_TEXT.search(node["description"]):
            print("dropped description: %s" % node["description"][:100].replace("\n", " "), file=sys.stderr)
            # A response must keep its description; no matching one is a response today.
            del node["description"]
        for v in node.values():
            dropInternalText(v)
    elif isinstance(node, list):
        for v in node:
            dropInternalText(v)


def filterPaths(paths):
    kept, counts = {}, {}
    for path, item in paths.items():
        if not path.startswith("/v2/"):
            continue
        out = {}
        for key, op in item.items():
            if key not in VERBS:
                out[key] = op
                continue
            tags = op.get("tags", [])
            if EXCLUDED_TAGS.intersection(tags):
                continue
            out[key] = op
            for tag in tags:
                counts[tag] = counts.get(tag, 0) + 1
        if any(k in VERBS for k in out):
            kept[path] = out
    return kept, counts


def pruneSchemas(spec):
    schemas = spec["components"]["schemas"]
    used, queue = set(), list(refs(spec["paths"]))
    while queue:
        ref = queue.pop()
        if not ref.startswith(REF_PREFIX):
            sys.exit("unexpected $ref %s" % ref)
        name = ref[len(REF_PREFIX):]
        if name in used:
            continue
        if name not in schemas:
            sys.exit("unresolved $ref %s" % ref)
        used.add(name)
        queue.extend(refs(schemas[name]))
    spec["components"]["schemas"] = {k: v for k, v in schemas.items() if k in used}


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    html_path = sys.argv[2] if len(sys.argv) > 2 else DEFAULT_HTML
    with open(sys.argv[1], encoding="utf-8") as f:
        spec = json.load(f)

    spec["paths"], counts = filterPaths(spec["paths"])
    if not counts:
        sys.exit("no /v2/ operations in %s" % sys.argv[1])
    pruneSchemas(spec)
    spec["tags"] = [t for t in spec.get("tags", []) if t["name"] in counts]
    spec["info"]["title"] = "KubeDB Platform API v2"
    spec["info"]["description"] = DESCRIPTION
    dropInternalText(spec)

    ops = sum(1 for item in spec["paths"].values() for k in item if k in VERBS)
    # "</" would end the script element.
    inline = json.dumps(spec, separators=(",", ":")).replace("</", "<\\/")
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(PAGE % {"ui": SWAGGER_UI, "openapi": spec["openapi"],
                        "paths": len(spec["paths"]), "ops": ops, "spec": inline})

    for tag in sorted(counts):
        print("%4d  %s" % (counts[tag], tag))
    print("%s: %d paths / %d operations, %d schemas" % (
        os.path.normpath(html_path), len(spec["paths"]), ops, len(spec["components"]["schemas"])))


if __name__ == "__main__":
    main()
