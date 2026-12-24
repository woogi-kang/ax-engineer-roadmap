# AX Glossary for Non-Developers

The goal is not memorizing technical terms. Understand the decision or risk each term represents.

| Term | Meaning in a workflow | Question to ask |
|---|---|---|
| AX | Short for AI Transformation: applying AI to company workflows and changing how the work is done. | Which workflow must change, and how, to count as success? |
| AX engineer | A person who finds work AI can support, connects it to existing systems, evaluates results, and operates it; titles and scope vary by company. | What is automated, and where does the person in charge decide? |
| FDE (Forward Deployed Engineer) | An engineer who works alongside customers or business teams to fit a product to real work. | Who takes over and operates what was built on site? |
| Terminal | A screen for controlling a computer by typing commands. | Which files does this command change or delete? |
| Git | A tool that records how files change and can restore an earlier state. | Can the record show who changed what, and why? |
| Capstone | The final exercise that combines what was learned into one complete piece of work. | Are the completion criteria and required evidence defined? |
| LLM | A model that reads and generates language; output can vary for the same input. | Who detects an incorrect result, and how? |
| Prompt | Instructions and context sent to a model; not a replacement for the entire workflow policy. | Who updates and tests it when rules change? |
| Token | A unit used to process text and calculate model cost; not identical to characters. | How are long-input cost and latency bounded? |
| Context | Instructions, documents, conversation, and state available to the current run. | Could stale or unauthorized information enter it? |
| RAG | Retrieval of relevant documents before generation; retrieved content is not automatically the source of truth. | Are source, freshness, and missingness visible? |
| Hallucination | An LLM stating unsupported content as if it were fact; fluent wording makes it hard to spot. | Can the supporting sentence be checked in the source? |
| Agent | A system that chooses steps and calls tools toward a goal; autonomy depends on design. | Which actions and stop conditions are allowed? |
| Agent Loop | Repeated observation, action selection, execution, and result review. | Where are step, cost, and permission limits enforced? |
| Tool call | A model request to search, read, send, or modify data. | Are read and write permissions separated? |
| API | A defined interface for systems to exchange data or execute functions. | Is it official, and are failures and duplicates handled? |
| MCP | A protocol for standardizing connections between AI applications and external tools or data. | Are connection, access control, and business approval kept separate? |
| Schema | A contract describing fields and types in inputs or outputs. | Are required fields, allowed values, and versions defined? |
| Evaluation set | Normal, edge, and failure cases with expected judgments. | Does it include difficult real cases and prohibited outcomes? |
| Regression evaluation | Retesting after model, prompt, or tool changes. | Are before and after results compared on the same criteria? |
| Human approval | An authorized person allows a proposed action after reviewing evidence and criteria. | What does the approver inspect, and when must they reject? |
| Least privilege | Granting only the read and write permissions required for the task. | Does a read-only step have modification rights? |
| Prompt injection | An attempt to change the AI's rules by hiding instructions in a message or document. | If outside text is read as an instruction, are the available actions still limited? |
| Personally identifiable information (PII) | Information that can identify a person, such as a name, phone number, or account number. | Where is it blocked or removed before leaving the organization? |
| Fail-closed | Blocking instead of passing when a decision is unclear or a check fails. | Who picks up blocked items, and by when? |
| Sandbox | An isolated environment that cannot affect customers, money, or live systems. | Are test and production data clearly separated? |
| Log | A record of who ran what, with which versions, and what happened. | Can causes be traced without storing excessive personal data? |
| Rollback | Returning to a prior version or procedure after failure. | Has the rollback actually been rehearsed? |
| Manual fallback | The official procedure people use when automation stops. | Are owner, required input, and response time defined? |
| Harness | A shared foundation for inputs, outputs, evaluation, approval, records, and recovery. | Does it reuse validated contracts or force the first project's stack? |

## Roadmap codes at a glance

| Code | Meaning | Question that remains separate |
|---|---|---|
| `P1–P5` | Practice-project and execution-evidence stage | How far was the workflow actually built and verified? |
| `A0–A4` | Action authority given to AI | What may it recommend, and what may it execute? |
| `M0–M4` | Organizational ability to repeat operations across workflows | Can the organization keep operating this beyond one demo? |
| Evidence stage | Current level of published material | Is the evidence a design, simulation, pilot, or operating record? |

A higher number is not always better. Keeping autonomy low for high-harm or hard-to-reverse work can be the more mature decision.

## Recommended reading order

1. [Persona Selector](persona-selector.md)
2. [Business Practitioner Collaboration Guide](../tracks/business-practitioner.md)
3. [Outcomes and Boundaries](../delivery-lifecycle/01-outcomes-and-boundaries.md)
4. [Understand the Current Workflow](../delivery-lifecycle/02-workflow-discovery.md)
5. [Safe Assistant Project](../projects/01-safe-assistant.md)
