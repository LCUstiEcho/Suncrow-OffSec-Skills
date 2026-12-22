---
name: example-skill
description: >
  One or two sentences on the concrete outcome this skill produces and when it applies, using the words a
  user would say. Add a short "Not for ..." only when it prevents likely misrouting.
---

# Example Skill

One short paragraph: the goal, the produced outcome, and the boundary of this skill.

## When to use

- A concrete situation or symptom that should route here.
- The artifacts the user must provide (target URL, exported JSON, task id, …).

## Workflow

1. First step.
2. Decision rule and branch.
3. Produce the output artifact.
4. Hand-off to another skill when needed.

## Evidence and uncertainty

- Every conclusion cites its source: command output, field path, finding id, `file:line`.
- Separate `假设（待验证）` from `已确认（证据: …）`; write `UNVERIFIED` / `UNABLE TO CITE` instead of guessing.
- Never invent ids, CVE numbers, counts or tool output.

## Verification

- Concrete checks that prove the task succeeded (re-read the record, recount, re-run the health check).

## References

- `references/<topic>.md` — loaded only when the task needs the detailed table/checklist.

## 维护信息

- 职责 / 是否依赖 Suncrow / 对照基准（commit + 日期）/ 验证状态（是否实跑）/ 上游来源。
