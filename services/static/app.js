"use strict";

const byId = (id) => document.getElementById(id);
const question = byId("question");
const queryStatus = byId("query-status");
const queryResults = byId("query-results");
const clarificationPanel = byId("clarification");
const caseDetails = byId("case-details");
const queueStatus = byId("queue-status");
let pending = null;
let activeCase = null;

function node(tag, text, className) {
  const element = document.createElement(tag);
  if (text !== undefined) element.textContent = text;
  if (className) element.className = className;
  return element;
}

function action(label, onClick, className = "secondary") {
  const button = node("button", label, className);
  button.type = "button";
  button.addEventListener("click", onClick);
  return button;
}

function status(element, text, error = false) {
  element.textContent = text;
  element.classList.toggle("error", error);
}

async function request(url, body) {
  const options = body === undefined ? {} : {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body),
  };
  const response = await fetch(url, options);
  if (!response.ok) {
    const data = await response.json().catch(() => ({}));
    const detail = data.detail;
    const error = new Error(detail?.message || (typeof detail === "string" ? detail : "Request failed. Try again."));
    error.status = response.status;
    error.requestId = detail?.request_id;
    throw error;
  }
  return response.json();
}

const words = (value) => String(value).replaceAll("_", " ");
const joined = (values) => values.length ? values.join(", ") : "None";
const unique = (values) => [...new Set(values.filter(Boolean))];
const currency = (record) => [record.currency, record.amount].filter(Boolean).join(" ") || "Missing";
const reference = (record) => unique([record.invoice_id, record.invoice_number, record.record_id]).join(" / ");

function exposureView(exposure) {
  const view = node("section", undefined, "exposure");
  view.append(node("h4", "Additional unpaid exposure"));
  const totals = Object.entries(exposure.totals).map(([code, value]) => code + " " + value);
  view.append(node("p", totals.length ? totals.join(" · ") : "No confirmed estimate"));
  if (exposure.uncertain_components) {
    view.append(node("p", exposure.uncertain_components + " uncertain component(s), excluded from totals.", "notice"));
  }
  if (exposure.components.length) {
    const details = node("details");
    details.append(node("summary", "Calculation details"));
    for (const component of exposure.components) {
      const list = node("ul");
      list.append(node("li", "Records: " + joined(component.record_ids)));
      if (component.status === "uncertain") {
        list.append(node("li", "Uncertain: " + joined(component.reasons)));
      } else {
        list.append(node("li", "Counted: " + joined(component.counted_record_ids)));
        if (component.baseline_record_id) list.append(node("li", "Legitimate baseline: " + component.baseline_record_id));
        if (component.settled_record_ids.length) list.append(node("li", "Paid settlement: " + joined(component.settled_record_ids)));
        if (component.attributed_elsewhere?.length) {
          list.append(node("li", "Counted in another case: " + joined(component.attributed_elsewhere)));
        }
      }
      const excluded = Object.entries(component.excluded).map(([id, reason]) => id + " (" + reason + ")");
      if (excluded.length) list.append(node("li", "Excluded: " + joined(excluded)));
      if (component.shared_component) list.append(node("li", "This component also includes evidence outside this view."));
      details.append(list);
    }
    view.append(details);
  }
  return view;
}

const recordFields = {
  record_id: "Record ID", invoice_id: "Invoice ID", invoice_number: "Invoice number",
  supplier_id: "Supplier ID", supplier_name: "Supplier", invoice_date: "Invoice date",
  billing_period: "Billing period", amount: "Amount", currency: "Currency", status: "Accounting status",
};

function recordCards(records) {
  const grid = node("div", undefined, "record-grid");
  for (const record of records) {
    const card = node("article", undefined, "record");
    card.append(node("h4", record.record_id));
    const data = node("dl");
    for (const [key, label] of Object.entries(recordFields)) {
      if (key === "record_id") continue;
      data.append(node("dt", label), node("dd", record[key] ?? "Missing"));
    }
    card.append(data);
    grid.append(card);
  }
  return grid;
}

function caseEvidence(evidence) {
  const block = node("div", undefined, "case-evidence");
  block.append(
    node("p", evidence.classification),
    node("p", "Confidence: " + evidence.confidence + " · Rule: " + words(evidence.rule), "muted"),
    recordCards(evidence.records),
  );
  const pairs = node("details");
  pairs.open = true;
  pairs.append(node("summary", "Pairwise matching evidence"));
  for (const pair of evidence.comparisons) {
    const group = node("div", undefined, "pair");
    const title = pair.records.join(" and ") + (pair.direct_link ? " — direct match link" : " — no direct match link");
    const table = node("dl");
    for (const [label, values] of [
      ["Date basis", [pair.date_basis]], ["Matched", pair.matched],
      ["Differing", pair.differing], ["Missing", pair.missing],
    ]) {
      table.append(node("dt", label), node("dd", joined(values.map(words))));
    }
    group.append(node("h4", title), table);
    pairs.append(group);
  }
  block.append(pairs);
  if (evidence.exposure) block.append(exposureView(evidence.exposure));
  return block;
}

function showResults(data) {
  queryResults.replaceChildren();
  queryResults.hidden = !data.tool_calls.length;
  for (const call of data.tool_calls) {
    const evidence = call.result;
    const result = node("article", undefined, "result");
    const title = evidence.operation === "scan" ? "Snapshot scan" : words(evidence.operation) + " lookup";
    result.append(node("h3", title), node("p", "Snapshot " + evidence.snapshot_id, "muted"));
    if (evidence.outcome === "ambiguous") result.append(node("p", "More than one target matched."));
    if (evidence.outcome === "not_found") result.append(node("p", "No invoice or supplier matched the specified target."));
    if (evidence.outcome === "empty") result.append(node("p", "No duplicate candidates found."));
    if (evidence.outcome === "evidence") {
      result.append(node("p", evidence.cases.length + " candidate group(s)"));
      if (evidence.operation !== "scan") result.append(recordCards(evidence.records));
      for (const evidenceCase of evidence.cases) {
        const matching = data.cases.find(({ evidence: item }) => item.rule === evidenceCase.rule &&
          item.records.map((record) => record.record_id).join() === evidenceCase.records.map((record) => record.record_id).join());
        const group = node("details", undefined, "candidate");
        group.append(node("summary", matching ? matching.case_id + " · " + matching.status : evidenceCase.classification));
        group.append(caseEvidence(evidenceCase));
        if (matching) group.append(action("Open review case", () => openCase(matching.case_id)));
        result.append(group);
      }
    } else if (evidence.outcome === "empty" && evidence.records.length && evidence.operation !== "scan") {
      result.append(recordCards(evidence.records));
    }
    if (evidence.exposure) result.append(exposureView(evidence.exposure));
    const trace = node("details", undefined, "trace");
    trace.append(node("summary", "Query evidence"));
    const traceValues = [
      "Request: " + data.request_id, "Model: " + data.model,
      "Tool call: " + call.tool_call_id, "Arguments: " + JSON.stringify(call.arguments),
      "Returned records: " + joined(evidence.records.map((record) => record.record_id)),
      "Cited records: " + joined(data.record_ids),
    ];
    for (const value of traceValues) trace.append(node("p", value));
    result.append(trace);
    queryResults.append(result);
  }
}

async function submitQuestion(value, choice = null) {
  if (!value.trim() || byId("query-submit").disabled) return;
  byId("query-submit").disabled = true;
  question.readOnly = true;
  clarificationPanel.querySelectorAll("button").forEach((button) => { button.disabled = true; });
  status(queryStatus, "Running query…");
  queryResults.hidden = true;
  try {
    const response = await request("/api/query", {
      question: value.trim(),
      clarification: pending ? {
        kind: pending.kind, question: pending.question, choices: pending.choices, selected: choice,
      } : null,
    });
    pending = response.clarification;
    clarificationPanel.replaceChildren();
    showResults(response);
    if (pending) {
      status(queryStatus, pending.prompt);
      const choices = node("div", undefined, "examples");
      for (const item of pending.choices) {
        choices.append(action(words(item.kind) + ": " + item.value, () => submitQuestion(item.value, item)));
      }
      choices.append(action("Start a new question", () => {
        pending = null;
        clarificationPanel.replaceChildren();
        status(queryStatus, "");
        question.focus();
      }));
      clarificationPanel.append(choices);
      question.value = "";
      question.focus();
    } else if (response.outcome === "out_of_scope") {
      status(queryStatus, "Ask about fictional invoices, suppliers, or possible duplicates.");
    } else {
      status(queryStatus, "Query complete.");
      await refreshQueue();
    }
  } catch (error) {
    const suffix = error.requestId ? " Request " + error.requestId + "." : "";
    status(queryStatus, error.message + suffix, true);
  } finally {
    byId("query-submit").disabled = false;
    question.readOnly = false;
    clarificationPanel.querySelectorAll("button").forEach((button) => { button.disabled = false; });
  }
}

async function refreshQueue() {
  try {
    const { cases } = await request("/api/cases");
    const rows = byId("queue-rows");
    rows.replaceChildren();
    byId("queue-table").hidden = !cases.length;
    status(queueStatus, cases.length ? cases.length + " case(s)" : "No cases in the review queue.");
    for (const entry of cases) {
      const row = node("tr");
      const cell = node("td");
      cell.append(action(entry.case_id, () => openCase(entry.case_id), "case-link"));
      row.append(cell);
      for (const value of [
        unique(entry.evidence.records.map((record) => record.supplier_name)).join(" / ") || "Missing",
        entry.evidence.records.map(reference).join(" · "),
        entry.evidence.records.map(currency).join(" · "),
        entry.evidence.confidence, entry.review_team, entry.status,
      ]) row.append(node("td", value));
      rows.append(row);
    }
  } catch (error) {
    status(queueStatus, error.message, true);
  }
}

function renderCase(entry, announcement = "") {
  caseDetails.replaceChildren();
  caseDetails.hidden = false;
  const heading = node("h3", entry.case_id);
  heading.tabIndex = -1;
  const close = action("Close case", () => {
    caseDetails.hidden = true;
    activeCase = null;
    byId("refresh-queue").focus();
  });
  const header = node("div", undefined, "section-heading");
  header.append(heading, close);
  caseDetails.append(header, node("p", entry.status + " · " + entry.review_team), node("p", "Snapshot " + entry.snapshot_id, "muted"));
  caseDetails.append(caseEvidence(entry.evidence));

  const form = node("form", undefined, "review-form");
  const choiceLabel = node("label", "Disposition");
  choiceLabel.htmlFor = "review-status";
  const choice = node("select");
  choice.id = "review-status";
  const prompt = node("option", "Select a disposition");
  prompt.value = "";
  choice.append(prompt);
  choice.required = true;
  for (const label of ["Under review", "Confirmed duplicate", "Misclassified by the agent"]) {
    const item = node("option", label);
    item.value = label;
    choice.append(item);
  }
  const noteLabel = node("label", "Review note (optional)");
  noteLabel.htmlFor = "review-note";
  const note = node("textarea");
  note.id = "review-note";
  note.maxLength = 500;
  note.rows = 3;
  const submit = node("button", "Save disposition");
  const feedback = node("p", announcement);
  feedback.setAttribute("role", "status");
  form.append(choiceLabel, choice, noteLabel, note, submit, feedback);
  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    submit.disabled = true;
    try {
      const updated = await request("/api/cases/" + encodeURIComponent(entry.case_id) + "/review", {
        revision: entry.revision, status: choice.value, note: note.value,
      });
      if (activeCase === entry.case_id) renderCase(updated, "Disposition saved.");
      await refreshQueue();
    } catch (error) {
      status(feedback, error.message, true);
      if (error.status === 409) form.append(action("Reload case", () => openCase(entry.case_id)));
    } finally {
      submit.disabled = false;
    }
  });
  caseDetails.append(form);

  const audit = node("section", undefined, "audit");
  audit.append(node("h4", "Review history"));
  if (!entry.audit.length) audit.append(node("p", "No dispositions recorded."));
  for (const event of entry.audit) {
    const item = node("article");
    item.append(node("p", event.prior_status + " → " + event.status), node("time", event.timestamp, "muted"));
    if (event.note) item.append(node("p", event.note));
    audit.append(item);
  }
  caseDetails.append(audit);
  heading.focus();
}

async function openCase(id) {
  activeCase = id;
  caseDetails.hidden = true;
  try {
    const selected = await request("/api/cases/" + encodeURIComponent(id));
    if (activeCase === id) renderCase(selected);
  } catch (error) {
    status(queueStatus, error.message, true);
  }
}

byId("query-form").addEventListener("submit", (event) => {
  event.preventDefault();
  submitQuestion(question.value);
});
document.querySelectorAll(".example").forEach((button) => {
  button.addEventListener("click", () => {
    if (byId("query-submit").disabled) return;
    pending = null;
    clarificationPanel.replaceChildren();
    status(queryStatus, "");
    question.value = button.dataset.question;
    question.focus();
  });
});
byId("refresh-queue").addEventListener("click", refreshQueue);
refreshQueue();
