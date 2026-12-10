# tasks_automation_reinstatement — Acemoglu & Restrepo (2022) task model

**Naming decision (grill R3 Q1):** the model formerly stubbed as
`ar_task_model` is named `tasks_automation_reinstatement` after its three
mechanisms — task content of production, automation of existing tasks,
reinstatement of new tasks. Reference: Acemoglu & Restrepo (2022), *Tasks,
Automation, and the Rise in US Wage Inequality*, Econometrica 90(5).

## Model sketch

Task-content production `Y = [∫_{N−1}^{N} y(x)^((σ−1)/σ) dx]^(σ/(σ−1))` over
tasks x; an automation set of tasks allocated to capital/AI by comparative
advantage; automation displaces labour (displacement effect) while new-task
reinstatement at the margin N restores labour content. U(j,a) := the
task-model aggregate with j the labour-market index (wage / unemployment)
and a the AI automation intensity.

## Why this branch is separate (dedicated subagent B)

`s = MRS(j,a)` has **no closed form** — the task-allocation equilibrium must
be solved numerically per path per step (root-find on the automation margin).
Own calibration phase: σ from the AR estimates (literature range — cite, do
not fabricate), automation share linked to AEI occupation weights / BOTZ
proxy. No runner until the numerical MRS solver and calibration are validated.

Sub-runs: Π → 2 j × 3 a = 6; worker → 2 j × 2 a = 4 (10 runs total).
Same artifact contract and gates as the closed-form branches.