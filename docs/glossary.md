# Technical Coding Glossary

Curated reference vocabulary (loaded on demand — not injected automatically into
every prompt) so humans and agents use consistent engineering terms across code,
docstrings, schemas, and reviews.

## Architecture & OOP

- **Abstraction**: Hiding implementation details behind a simpler interface.
- **Class / Object / Instance**: A class defines data and behavior; an instance is a concrete object created from it.
- **Dependency**: An external library, module, service, or component required by software.
- **Framework / Library / Module / Package / SDK**: Reusable units of software organization at increasing levels of scope.
- **Inheritance**: Extending behavior from a base class (prefer composition and `Interface`/`Protocol` boundaries where possible).
- **Interface**: A defined contract specifying how components interact without exposing internal implementation.
- **Method / Function / Parameter / Argument / Return Value**: Callable units, their named inputs, supplied values, and outputs.
- **Middleware**: Software operating between components for shared cross-cutting concerns (auth, logging, request processing).
- **OOP (Object-Oriented Programming)**: Organizing software around objects combining state and behavior.
- **Refactoring**: Restructuring code for readability and maintainability without changing observable behavior.
- **Scope / State**: The region where a name or credential applies, and the data representing a system at a given moment.

## Web, APIs & Security

- **API / Endpoint / REST / URL**: Interfaces and addresses exposing stateless operations over HTTP.
- **HTTP / HTTPS**: Request/response web protocols; HTTPS secures traffic with TLS encryption and authentication.
- **Authentication / Authorization**: Verifying identity vs. determining permitted actions/resources.
- **Access Token / API Key / OAuth 2.0**: Credentials and delegation frameworks authorizing client access.
- **CRUD**: Create, Read, Update, Delete persistence operations.
- **Idempotency**: Repeating an operation produces the same intended effect as performing it once (critical for safe retries).
- **Latency / Timeout**: Elapsed operation time and the upper bound after which an incomplete call fails fast.
- **Payload / Webhook**: Request/response data body, and event-driven HTTP callbacks.
- **Prompt Injection**: Attempting to manipulate an AI system via conflicting instructions embedded in untrusted input.
- **Sandbox**: Isolated environment restricting execution privileges and side effects.
- **Environment Variable / Configuration**: Externalized runtime settings supplied outside source code.

## Data, Typing & Runtime

- **Schema / Validation / Serialization / Parsing**: Formal data contracts, rule checks, wire conversion, and syntax analysis.
- **JSON / SQL / Query / Database / Vector Database**: Structured interchange format and data storage/retrieval systems.
- **Data Type / Data Structure / Type Casting**: Value classifications (`Boolean`, `Integer`, `String`, `Array`, `Null`), organization, and explicit conversion.
- **Asynchronous (Async) / Concurrency / Thread / Queue / Cache**: Non-blocking execution, overlapping task coordination, buffering, and temporary fast storage.
- **Hash / Session / Error / Exception / Stack Trace / Logging**: Integrity/lookup digests, logical client state, fault signaling, diagnostics, and observability.

## Engineering Workflow & Tooling

- **Test Case / Unit Test / Debugging / Bug / Patch**: Targeted behavioral verification, defect isolation, and focused fixes.
- **Git / Repository / Branch / Commit / Pull Request (PR) / Version Control**: Change history, isolated development lines, and code review units.
- **Build / Compilation / Runtime / Pipeline / Container / Docker / Deployment**: Packaging, validation, execution, and shipping stages.
- **CLI / GUI / IDE / UI / Frontend / Backend / Client / Server / Cloud Computing**: User and runtime boundaries across the stack.

## AI & Agentic Engineering

- **Agent (AI) / Tool Calling (AI) / Workflow**: Goal-directed AI system invoking defined external tools in a structured sequence.
- **LLM / Inference / Prompt / Context Window / Token (AI)**: Model execution mechanics and the token budget governing cost and memory.
- **Memory (AI Agent) / RAG / Embedding**: Persistent/retrieved context and semantic vector lookup.
- **Hallucination (AI)**: Unsupported or fabricated output presented as fact—mitigated by deterministic tests, linters, and typecheckers.
