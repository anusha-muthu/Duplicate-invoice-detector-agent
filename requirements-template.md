# Nitro for Agent Requirement Template

Copy this file to a project-specific name and complete every applicable section. The same template works for new and existing projects. Use `Not applicable` when a section does not apply and `Unknown — help me decide` when you need guidance.

Do not include passwords, tokens, API keys, or other secrets. Attach or explicitly reference the completed file when you start `$nitro-for-agent-workflow`.

## Request

- Work name: `<short-kebab-case-name>`
- Primary agent runtime: `IAT Agent SDK`
- Request type: `<new application | change to existing application | migration to IAT Agent SDK | validation>`

Use a short kebab-case work name, such as `office-hours-assistant`. The workflow uses the same value to identify the work in its files and commands.

### Goal

Describe in your own words what you want to build, why it matters, and what a successful result looks like. Include as much context as is useful; this does not need to be one sentence.

`<Write your goal here.>`

## Problem And Users

- Problem to solve: `<problem and current pain>`
- Target users: `<who uses the agent and in what context>`
- Desired outcome: `<measurable or observable result>`

## Existing Project Context

- Current behavior: `<what the application does today, or Not applicable for a new project>`
- Behavior to preserve: `<what must continue working, or Not applicable>`
- Known constraints: `<existing interfaces, dependencies, directories, or policies that matter>`
- Requested migrations: `<explicitly requested migration, or Not applicable>`

## Agent Behavior

Describe the experience you want in natural language. For example: what a user asks for, how the agent should help, what it should return, and how it should handle unclear, unsafe, or failed requests.

- Desired behavior: `<plain-language description>`
- Human approval or escalation: `<when it is needed and what should happen>`

## Optional Technical Details

- Required tools, APIs, services, or MCP servers: `<name and purpose, if known>`
- Data handled: `<sources, sensitivity, retention, and privacy requirements>`
- Technical preferences or existing systems: `<only if relevant; plain language is fine>`
- Authentication and authorization: `<roles, secret references, or existing mechanisms; never secret values>`

## Acceptance And Validation

- Acceptance criteria: `<observable conditions that must be true>`
- Existing behavior that must still pass: `<regression expectations, or Not applicable>`
- Required files, interfaces, or configuration paths: `<paths or contracts, if known>`
- Live model calls during Build or Validation: `<allowed | not allowed>`

## Evaluation Examples

Provide 1-3 realistic, redacted examples that the harness can use for optional real-world Evaluation after Validation. State the desired outcome in natural language; it does not need to prescribe implementation details.

- Real-world Evaluation after Validation: `<requested | not requested>`

### Golden Example 1

- Scenario: `<realistic user situation>`
- Input: `<the request or payload the user would send>`
- Desired output or outcome: `<what a good response should contain or accomplish>`
- Pass criteria: `<how to judge this example>`

### Golden Example 2

- Scenario: `<optional>`
- Input: `<optional>`
- Desired output or outcome: `<optional>`
- Pass criteria: `<optional>`

### Golden Example 3

- Scenario: `<optional>`
- Input: `<optional>`
- Desired output or outcome: `<optional>`
- Pass criteria: `<optional>`

## Open Decisions

- Known questions or decisions still needed: `<question, preferred answer if any, and impact>`
- Assumptions the workflow may use: `<only low-risk assumptions>`
