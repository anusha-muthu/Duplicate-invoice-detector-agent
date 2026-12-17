# Duplicate Invoice Detection Agent

## Request

- Work name: `duplicate-invoice-detection`
- Primary agent runtime: `IAT Agent SDK`
- Request type: `new application` within the existing Nitro project

## Goal

Build and validate a Duplicate Invoice Detection Agent with Nitro for Agent and Codex. The agent reviews fictional supplier invoice records from a JSON fixture, identifies groups that may contain duplicate submissions, explains its findings, estimates potential additional payment exposure, and routes candidates to a mock accounts-payable review queue for management review.

Use the locally installed Qwen model for natural-language queries and tool calling if the installed IAT Agent SDK and model support that integration. Otherwise, use and document the deterministic fallback described below.

## Problem And Users

- Problem to solve: Supplier invoices may be submitted or entered more than once. If a duplicate is processed without review, the organization could pay the same invoice twice.
- Target users: Internal accounts-payable and finance employees, including the designated finance management reviewers.
- Desired outcome: Internal finance reviewers can ask whether invoices may be duplicated, inspect grouped evidence and risk in a browser-based interface, and record a human review outcome.

## Existing Project Context

- Current behavior: Not applicable; this is a new agent/use case in the existing Nitro project.
- Behavior to preserve: Preserve the existing Nitro project structure, configuration, and unrelated files.
- Known constraints: Use the existing Nitro project in WSL2, fictional JSON data, and a local Qwen model if supported. No database, live ERP or accounting system, real supplier data, or external notification service is required for the demo.
- Requested migrations: Not applicable.

## Agent Behavior

- Demo interface: Reviewers start the application from the Nitro project root in WSL2 and interact with it through a locally served browser frontend. The local Qwen and fallback modes use the same frontend. A local backend/API may support the UI, but it must use the same mock invoice service and matching rules in both modes. The demo is internal and uses fictional data only; it is not a public customer-facing site.
- Frontend design: Provide a natural-language question field with an example such as “Are there any supplier invoices that might have been submitted more than once?” and a clear action to run the scan. Show loading, empty, and error states. Present a summary with candidate group count and additional payment exposure by currency. Provide an accounts-payable queue with case ID, supplier, invoice references, amounts/currencies, confidence, assigned review team, and status. Selecting a case opens a detail view that displays the invoices side by side, highlights matching and differing fields, explains the flag and risk calculation, and shows the data snapshot. Provide reviewer controls to set the case to **Under review**, **Confirmed duplicate**, or **Misclassified by the agent**, with an optional note. The UI must make clear that these are review decisions and must not present controls to approve, reject, void, hold, or pay an invoice. Keep statuses and explanations understandable without relying on color alone.
- Desired behavior: For a request such as “Are there any supplier invoices that might have been submitted more than once?”, examine the fixture and return suspected duplicate groups, matching invoices, explanations, confidence, review status, and a risk summary.
- Targeted invoice lookup: Accept a submitted-record ID (`record_id`), underlying invoice ID (`invoice_id`; for example, “Find duplicates for invoice ID 1001”), or supplier-facing invoice number. Return the requested invoice details and any suspected duplicate candidates connected to it, including their details, match explanations, confidence, review status, and risk contribution. If the invoice exists but has no candidates, say so clearly. If the ID or invoice number is not found, say that it was not found. Do not return unrelated invoices as duplicates.
- Targeted supplier lookup: Accept a supplier ID or supplier name (for example, “List possible duplicate invoices for supplier Acme Supplies”). Return that supplier’s invoice records that belong to suspected duplicate groups, grouped with the possible duplicate records and explanations. Do not imply that every invoice from the supplier is a duplicate. If the supplier name matches multiple suppliers, ask the reviewer to choose; prefer a supplier ID when available. If no candidate groups exist for that supplier, say so.
- Query clarification: If a request contains multiple invoice IDs and does not clearly ask for a comparison, ask which invoice to check before running a targeted lookup. If it names multiple suppliers ambiguously, ask which supplier is intended. After clarification, accept a bare invoice ID or supplier ID/name and continue the lookup.
- Invoice comparison: Compare supplier identity, invoice number, invoice date, amount, and currency. Normalize safe variations such as case, whitespace, and common invoice-number separators. Use vendor/supplier IDs when present. Treat `record_id` as the unique ID for each submitted record. Treat `invoice_id` as the unique identifier of the underlying invoice when present; if it is absent, use the normalized supplier-facing `invoice_number` as the invoice identifier. In this fictional fixture, the selected invoice identifier is assumed unique across the dataset. If the same invoice identifier appears in multiple records, label the group **Duplicate detected — pending management review** and route it to management, regardless of whether supplier, date, amount, or currency details differ. Show all matching records and clearly explain any field mismatches; a reviewer must still make the final confirmation. If invoice identifiers differ but supplier identity, invoice date, amount, and currency match or are sufficiently similar under documented tolerances, label the records **Possible duplicate — management review required** and explain the similarities. Similar amount alone is not sufficient, because recurring charges may be legitimate. Do not auto-confirm either classification.
- Candidate explanations: For each group, show the source record IDs and relevant field values. Explain which values matched, which differed, and why the group was flagged. Do not present a candidate as a confirmed duplicate before a human reviewer decides.
- Recurring transactions: Repeated amounts alone are not enough to flag duplicates. Consider invoice number, supplier identity, billing period/date, and other available fixture fields. When records may represent legitimate recurring charges, explain that possibility and route uncertain cases for review.
- Incomplete or conflicting data: Do not invent missing invoice details. Explain when missing or conflicting fields lower confidence; still show a candidate only when available evidence meets the configured matching rules.
- No candidates: Say that no potential duplicate groups were found in the records checked, and identify the fixture or data snapshot reviewed.
- Review queue: Add each detected candidate group to a mock accounts-payable review queue and route it to the designated finance management team. Include the candidate invoices, match explanations, confidence, and estimated additional payment exposure. Set newly created cases to **Pending management review**. Avoid creating duplicate queue cases for the same group on repeated scans; identify an existing case and update or report it according to the project’s established pattern.
- Review outcomes: A reviewer can record **Confirmed duplicate** or **Misclassified by the agent**, with an optional note. Keep the status, reviewer decision, note, and timestamp in the mock audit history. Support statuses such as **New**, **Pending management review**, **Under review**, and the final review outcomes.
- Human decision boundary: Detection is advisory. The agent must not reject, approve, void, hold, or pay invoices, and must not change their accounting status. Management reviewers make the disposition decision. The demo must not send real messages or modify a live finance system.
- Risk summary: Show the number of candidate groups and a potential additional payment amount, broken down by currency when currencies differ. State which records were included and how the amount was calculated. Exclude already-paid, voided, and otherwise ineligible invoices from the unpaid payable exposure according to the fixture’s documented rules. If a valid paid invoice is the evidence that another eligible unpaid invoice may be a duplicate, explain how that case contributes to exposure without counting the paid invoice itself as an additional payable amount. Avoid counting a group’s one expected legitimate payable invoice as an extra payment when no paid invoice already establishes that the invoice has been settled.
- Out-of-scope request: Briefly explain that the agent detects and explains potential duplicate supplier invoices and routes them for human review.
- Human approval or escalation: The queue is a mock, read/write review artifact for the demo. Follow Nitro’s approval steps for workflow decisions and review any proposed managed project-file changes before approving them.

## Optional Technical Details

- Data and service: Create a small static JSON fixture of fictional invoices and a mock invoice service that loads records, scans them, and returns candidate groups. Use the same service and matching rules in both model-driven and fallback modes. Include examples of a repeated invoice identifier with all details matching, a repeated invoice identifier with supplier/date/amount mismatches, different invoice identifiers with otherwise similar supplier/date/amount/currency details, and a recurring same-amount charge, an invoice with missing delivery/payment metadata if applicable, and paid/voided/ineligible records.
- Suggested invoice fields: `record_id` (unique ID for each submitted record), optional `invoice_id` (underlying invoice identifier), `invoice_number` (supplier-facing identifier and fallback when `invoice_id` is absent), `supplier_id` (when available), `supplier_name`, `invoice_date`, `amount`, `currency`, `status`.Keep the fixture minimal and document the meaning of each field and status. Treat record ID, invoice identifier, and supplier ID as distinct lookup keys.
- Review queue and audit history: For the demo, store review cases and decisions in a local JSON file or another lightweight project-approved fixture format. Make clear that this is mock state and not an accounting system. Include a stable case/group identifier so repeat scans do not silently create duplicate review cases.
- Matching approach: Prefer explicit, explainable rules over an opaque similarity score. If confidence levels are used, document their factors and thresholds. Supplier aliases or fuzzy matching should be opt-in/configurable and visible in the explanation; do not silently merge suppliers based only on similar names.
- Risk calculation: Document the exposure formula and status eligibility rules in the project. Do not sum different currencies together. Avoid double-counting invoices across overlapping candidate groups. If the fixture cannot determine an amount reliably, label exposure as unavailable or uncertain rather than guessing.
- Model: Verify the exact locally installed Qwen model tag and endpoint. If the runtime is Ollama, check `ollama list`. Use the installed model. If its identity is ambiguous, ask the team for the tag. Cloud model calls are outside this project scope.
- Tool registration: Check which mechanism the installed IAT Agent SDK supports. Prefer direct tool registration when supported. Use the Service SDK if the supported integration requires it. Verify actual model-driven invocation of the invoice scan/lookup tool and ground the answer in its returned records.
- Fallback: If local Qwen cannot run through the SDK or cannot reliably call the registered tool, use deterministic query handling to trigger the same invoice service and matching rules. The fallback must support global scans, invoice ID/invoice number lookups, supplier lookups, and management queue/review operations through the same browser frontend. Document the specific blocker and which mode was validated.
- Data protection: Use fictional records only. Do not add real invoice data, credentials, or production finance-system connections to the demo.

## Acceptance And Validation

- Acceptance criteria:
  - A reviewer can start the demo from the Nitro project root in WSL2, open the local frontend, ask “Are there any supplier invoices that might have been submitted more than once?”, and see a summary and grouped results in the browser.
  - The frontend provides a usable queue and case detail view, shows loading/empty/error states, and supports reviewer dispositions with an optional note. Dispositions update only the mock queue and audit history.
  - Each candidate group shows its invoice records, source IDs, relevant fields, and a clear explanation of why it was flagged, including material differences and uncertainty.
  - For any repeated invoice identifier, show **Duplicate detected — pending management review**, even when supplier, date, amount, or currency details differ; explain the mismatches and do not mark it confirmed before a reviewer decides. If invoice identifiers differ but supplier identity, date, amount, and currency match or meet documented similarity tolerances, show **Possible duplicate — management review required**. Do not flag based on amount alone.
  - A targeted query for an invoice ID or invoice number returns that invoice and only its related candidate groups, with explanations and risk contribution; an existing invoice with no candidates is reported as such.
  - A targeted supplier query returns that supplier’s records in candidate groups, does not label all supplier invoices as duplicates, and asks for clarification when the supplier name is ambiguous.
  - Repeated same-amount charges are not treated as confirmed duplicates solely because the amount matches; recurring-charge context is explained where available.
  - The summary reports the number of candidate groups and additional payment exposure, explains the calculation, separates currencies, and excludes paid, voided, or otherwise ineligible records as defined by the project rules.
  - A candidate is added to the mock accounts-payable queue with **Pending management review**, assigned to the designated finance management team, and includes its evidence and estimated exposure.
  - Re-running detection does not silently create duplicate queue cases for an unchanged candidate group.
  - A reviewer can record **Confirmed duplicate** or **Misclassified by the agent**, with an optional note; the decision and timestamp appear in the mock audit history.
  - The agent does not approve, reject, void, hold, or pay invoices and does not modify live systems or send real notifications.
  - If Qwen integration succeeds, validation evidence shows a natural-language request invoking the registered invoice tool and a response grounded in the tool result.
  - If fallback is needed, it returns the same functional results through the same mock service and browser interface.
- Existing behavior that must still pass: Not applicable; preserve unrelated files and existing Nitro project behavior.
- Live model calls during Build or Validation: Allowed for the locally installed Qwen instance. Cloud model calls are outside project scope.
- Deliverables: Record the Nitro workflow, frontend design and interaction flow, design and matching decisions, fixture schema, risk calculation and eligibility rules, exact commands to start the local frontend, review-queue behavior, validation results, and evidence. Record the Qwen tag if used, whether model-driven tool calling worked, which mode was validated, and any checks that could not run.

## Evaluation Examples

- Evaluation: Run after Nitro Validation through the browser frontend and record the mode used.
- Exact duplicate. Input: “Are there any supplier invoices that might have been submitted more than once?” Expected: The matching fixture records appear together with the matching fields and candidate explanation. Pass if supplier identity, invoice number, date, amount, and currency are accurately represented and a review case is created.
- Repeated invoice identifier, including across different suppliers. Expected: Show **Duplicate detected — pending management review** even if other fields differ, explain any mismatches, and wait for a management decision before marking it confirmed.
- Different invoice identifiers with matching/similar supplier, date, amount, and currency. Expected: Show **Possible duplicate — management review required** with the supporting similarities; do not auto-confirm.
- Same amount only, such as a recurring monthly charge. Expected: Do not flag it as a possible duplicate based on amount alone.
- Targeted invoice lookup. Input: “Find duplicates for invoice ID 1001.” Expected: Return records carrying `invoice_id` 1001 and their connected candidate details, or clearly say there are no candidates; do not return unrelated invoices.
- Targeted supplier lookup. Input: “List possible duplicate invoices for supplier Acme Supplies.” Expected: Return only candidate groups involving that supplier, with counterpart invoice details and explanations. If the supplier name is ambiguous, ask which supplier to check.
- Recurring same-amount charge. Expected: The agent does not label it a confirmed duplicate based only on amount; it explains the recurring-charge possibility and routes it for review only if other evidence meets the candidate rules.
- Ineligible invoice. Expected: Paid, voided, or otherwise ineligible records are handled according to the documented risk rules. Pass if the risk summary explains inclusions/exclusions and does not count an ineligible invoice as an unpaid payable amount.
- Review disposition. Expected: In the browser case detail view, a reviewer can mark a group **Confirmed duplicate** or **Misclassified by the agent**, optionally add a note, and see the recorded result in mock audit history.
- Repeat scan. Expected: Re-running the same scan does not create another case for an unchanged group.

## Technical Checks After Requirements Approval

- Verify the installed Qwen tag (exact model name and version) and endpoint (local address used to reach the model).
- Check how the installed IAT Agent SDK exposes the invoice service to the model. Run browser interactions for a global scan, invoice ID lookup, and supplier lookup to verify that Qwen calls the registered tool with the expected operation and uses the returned records. If the check fails, record the reason and validate fallback mode through the same frontend.
- Verify the matching, risk calculation, review queue, repeated-scan behavior, and audit-history behavior against the fictional fixture. Record the exact commands and results.
- Run the Nitro readiness and validation workflow and record any failed prerequisite with its exact error.

