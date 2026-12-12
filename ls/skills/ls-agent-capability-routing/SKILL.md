---
name: ls-agent-capability-routing
description: Use only for an explicit request to reproduce a LocalSetup Agent-* lane recommendation from the experimental static matrix. The active client owns model, effort and worker selection.
metadata:
  version: "1.1"
---

# LocalSetup Agent Routing

Use this skill for compatibility with an existing `Agent-*` request or receipt.
For ordinary delegation use the active client's role configuration directly.
The selector reads only its bundled matrix and writes a
share-safe JSON receipt. It does not select a client model, effort, permission,
or worker configuration.

## Select a lane

Provide a closed JSON request on standard input or in a file:

```bash
python3 scripts/agent_routing.py select --request request.json
```

```bash
printf '%s' '{"schema":"agent_routing_request_v1","task_class":"routine","risk":"low","required_capabilities":[]}' \
  | python3 scripts/agent_routing.py select --request -
```

Treat `rejected` and `offline` receipts as typed results. Do not add a model,
price, account, observation, permission, or Ultra override to the request.
Request input is limited to 65,536 UTF-8 bytes; oversized, unavailable, or
malformed input is returned as a rejected `invalid_request` receipt after the
bundled resource passes validation. Resource validation runs first, so an invalid
or expired resource returns `resource_invalid` or `resource_stale` without
reading or classifying the request.

## Boundaries

- The matrix is static reviewed evidence. Unknown capability evidence never
  satisfies a request.
- `fresh_until` is the repository's local review-expiry policy, not an upstream
  freshness guarantee.
- `Agent-*` is a LocalSetup routing-policy label, not a provider model claim.
- The selector is read-only and does not inspect runtime availability or
  observations.
