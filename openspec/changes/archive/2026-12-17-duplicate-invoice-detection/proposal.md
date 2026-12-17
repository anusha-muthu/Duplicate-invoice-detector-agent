# Duplicate Invoice Detection Proposal

Status: ready for approval

## Why

Give accounts-payable staff a way to identify duplicate submissions and estimate exposure before a reviewer makes a decision.

## What Changes

Add a local WSL2 browser demo, a fictional invoice fixture, shared matching and exposure rules, and a persistent mock management queue.

## Nitro for Agent Scope

- Primary agent runtime is IAT Agent SDK. The local Ollama model is `qwen3:1.7b`.
- Deterministic query handling remains a documented, inactive fallback. An Ollama failure surfaces in the browser and in validation evidence.

## Impact

The demo reads fictional invoice records and writes review decisions and audit events to local mock state. Review controls affect this state only.

## Summary

Reviewers can scan the fixture, find candidates related to a specific invoice or supplier, and inspect the evidence and additional payment exposure before recording a disposition.

## Problem Statement

Duplicate invoice submissions can cause duplicate payments. Finance needs to distinguish repeated submission identifiers from otherwise similar records and legitimate recurring charges.

## Target Users

Accounts-payable staff and designated finance management reviewers.

## Goals

- Explain every flag and material field conflict with traceable evidence.
- Preserve review decisions and history across rescans.
- Demonstrate local model-driven tool calling when the WSL runtime can reach Ollama.

## Non-Goals

Real invoice data, accounting changes, payment execution, external notifications, cloud model calls, and production deployment are outside the demo scope.

## Functional Requirements

- Support full scans, lookups by record ID, invoice ID or invoice number, and lookups by supplier ID or name. Clarify ambiguous targets and accept a bare identifier or name in response.
- Flag repeated invoice identifiers even when supplier, date, amount, or currency conflict. Use the underlying invoice ID when present and the normalized invoice number otherwise.
- For differing identifiers, require matching supplier identity, billing period when both provide one or invoice date otherwise, amount, and currency. Use zero date and amount tolerance. Show matched, differing, and missing fields. Account for recurring periods.
- Explain candidate classification and confidence, and calculate additional unpaid payment exposure by currency with documented eligibility and uncertainty. Exclude paid and ineligible amounts, reserve a legitimate payable when settlement is unproven, and eliminate double counting.
- Create stable mock queue cases assigned to finance management. Support pending, under review, confirmed duplicate, and misclassified outcomes with timestamped history and optional notes.
- Provide loading, empty, clarification, and error states, an exposure summary, side-by-side records, explanations, and the reviewed data snapshot.

## Non-Functional Requirements

- Serve the browser on the local demo machine. Both query modes share the same invoice service, evidence, and review queue.
- Keep rules and risk calculations deterministic and explainable. Use accessible status text.

## Inputs And Outputs

- Inputs include fictional JSON invoices, browser questions, clarification responses, and reviewer dispositions.
- Outputs include candidate groups, case details, risk totals by currency, and mock audit history.

## Constraints

- Start from the project root using the recorded Nitro layout.
- WSL2 reaches the local Ollama endpoint at `http://127.0.0.1:11434` through mirrored networking. Ollama lists `qwen3:1.7b` with tool support. The approved transport uses the installed IAT SDK's OpenAI-compatible client with Ollama's loopback-only `/v1` endpoint and the existing dependency set.

## Success Metrics

The browser returns grounded and correctly scoped evidence, deduplicates repeat-scan cases, and records auditable review actions. A successful live check records actual Qwen tool calls and grounded browser responses.

## Acceptance Criteria

1. Start the demo from the project root and run a scan from the browser. Verify grouped evidence, queue assignment, and exposure by currency.
2. Verify repeated identifiers with conflicts, differing identifiers with matching evidence, recurring same-amount charges, ambiguous targets, missing fields, and payment eligibility.
3. Verify invoice and supplier lookups, review outcomes, notes, and repeated scans through the browser.
4. Verify browser requests for a scan, invoice lookup, and supplier lookup invoke the invoice tool with `qwen3:1.7b` and ground results in its output. Report the exact error and the unverified checks if a local endpoint or runtime prevents live proof. Keep deterministic mode inactive.
