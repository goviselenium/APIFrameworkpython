Here is the complete content formatted for `tem_Framwork.md`. Copy and save it directly into your project root or template library to reuse whenever generating a new framework with AI:

```markdown
# AI-Generated Framework Documentation Standard (`tem_Framwork.md`)

Use this specification whenever creating a new framework with AI (test automation, web API, data pipeline, frontend library, etc.). In addition to working code, the AI should generate these supporting artifacts so the reasoning, standards, and function-level behavior remain clear and reproducible.

---

## 1. Standard Folder Layout

```text
<framework-name>/
├── README.md                      # Setup, run commands, quick start
├── ARCHITECTURE.md                # High-level design, folder map, trade-offs
├── CODING_STANDARDS.md            # Naming, typing, docstrings, anti-patterns
├── AGENTS.md                      # Concise rulebook for AI generation/extension
└── docs/
    ├── FRAMEWORK_REFERENCE.md     # Function-by-function catalog
    ├── DEPENDENCIES_AND_HOOKS.md  # Shared wiring, middleware, lifecycle map
    ├── CONFIG_AND_DATA.md         # Environments, data sources, secrets strategy
    ├── TEMPLATES.md               # Golden boilerplate examples
    └── adr/
        └── 001-<key-decision>.md  # Dated architectural trade-offs

```

---

## 2. Required Supporting Documents

### A. The "Why" — Design & Reasoning

* **`ARCHITECTURE.md`**
* **Pattern & Paradigm Choice:** Why the chosen architecture (e.g., layered, modular, plugin-based, POM) and execution model (sync vs. async, monolith vs. microservices) were selected over alternatives.
* **Directory Map:** A tree showing the responsibility of each folder and core entry-point file.
* **Lifecycle & State Flow:** How initialization, configuration, state management, error handling, and teardown work end-to-end.


* **`docs/adr/001-<key-decision>.md` (Architecture Decision Records)**
* Short, numbered files capturing major trade-offs using the format:
* **Context** → **Decision** → **Alternatives Rejected** → **Consequences**





### B. The "Rules" — Standards & AI Guardrails

* **`CODING_STANDARDS.md`**
* **Naming & Structure:** File, folder, class, function, and variable naming conventions.
* **Code Quality Rules:** Type hinting, docstring/comment format, logging standards, and error-handling conventions.
* **Anti-Patterns (Do Not Do):** Explicit list of forbidden practices (e.g., hardcoded secrets, swallowing exceptions, circular imports, duplicating shared utilities).
* **Tooling Configs:** Linting, formatting, and static-analysis rules for automated checks.


* **`AGENTS.md`**
* A concise, copy-pasteable rulebook fed back into future AI sessions whenever extending or replicating the framework. Summarizes mandatory base classes, reusable helpers, import rules, and verification commands.



### C. The "What" — Functionality Catalog

* **`docs/FRAMEWORK_REFERENCE.md`**
* A structured inventory of core modules, classes, and reusable functions:



| Module / File | Function / Class | Purpose | Inputs / Params | Output / Return | Side Effects | Usage Example |
| --- | --- | --- | --- | --- | --- | --- |
| `<path>` | `<name>` | `<summary>` | `<args & types>` | `<return type>` | `<I/O, state, none>` | `<snippet>` |

* **`docs/DEPENDENCIES_AND_HOOKS.md`**
* A mapping of shared dependencies, middleware, fixtures, or plugins:



| Name | Location | Scope / Lifetime | What It Provides | Execution Order | Consumed By |
| --- | --- | --- | --- | --- | --- |
| `<name>` | `<file>` | `<scope>` | `<object/behavior>` | `<order/hook>` | `<modules>` |

### D. The "How-To" — Replication & Usage

* **`README.md`**
* Prerequisites, installation steps, environment variable setup (`.env.example`), and exact CLI commands for running, testing, debugging, and building.


* **`docs/CONFIG_AND_DATA.md`**
* How environments (`dev`, `qa`, `prod`) are switched, where configuration and sample data live, and how secrets/credentials are injected safely.


* **`docs/TEMPLATES.md`**
* One minimal, idiomatic "golden example" of each core building block (e.g., a base module, a feature module, and a test file) to anchor future AI code generation.



---

## 3. Reusable Prompt Block

Append this block to any prompt when asking an AI to generate a new framework:

> In addition to the working code, generate the following supporting documentation so the framework is self-explanatory and reproducible:
> 1. `README.md` — Prerequisites, setup steps, `.env.example`, and run/test/debug commands.
> 2. `ARCHITECTURE.md` — Design pattern rationale, folder responsibility map, and end-to-end lifecycle/state flow.
> 3. `CODING_STANDARDS.md` — Naming, typing, docstring format, error handling, logging, linting rules, and explicit anti-patterns to avoid.
> 4. `AGENTS.md` — A concise rulebook summarizing constraints, base classes, and conventions so future AI sessions follow this exact pattern.
> 5. `docs/FRAMEWORK_REFERENCE.md` — A table/catalog of every reusable module and function (Purpose, Inputs, Outputs, Side Effects, Usage Example).
> 6. `docs/DEPENDENCIES_AND_HOOKS.md` — Shared dependencies, fixtures/middleware, scopes, and execution order.
> 7. `docs/CONFIG_AND_DATA.md` — Environment switching, config files, test/sample data layout, and secret injection.
> 8. `docs/TEMPLATES.md` — One golden example of each core building block to use as a blueprint when extending the framework.
> 9. `docs/adr/001-<decision>.md` — Brief Architecture Decision Records for the top 2–3 key technical trade-offs made.
> 
> 

```

```