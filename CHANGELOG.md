# Changelog

All notable changes to Aetherius will be documented in this file.

## [2.3.0] - 2025-12-13

### Added

#### AI IDE Integration (AETHERIUS_DYAD_ENABLED)
- **Dyad Bridge** (`jarvis/ide/dyad_bridge.py`) - Subprocess interface to Dyad AI IDE
  - Natural language code generation ("build login form" → generated code)
  - Debug and explain nodes for code analysis
  - Local stub fallbacks when Dyad not installed
  - Offline-safe with Ollama support

- **IDE Chain** (`jarvis/ide/ide_chain.py`) - Code generation workflow
  - Chain: prompt → generate → debug → explain → output
  - Manifesto principles injected as meta-prompt
  - Hallucination verification checks
  - Confidence scoring with violation detection

- **WorkflowEngine IDE Integration** (`jarvis/classes/workflow.py`)
  - `create_ide_chain()` - Creates IDE workflow nodes
  - `register_ide_actions()` - Registers IDE actions
  - `run_ide_chain()` - Async IDE chain execution

#### Streamlined Setup
- **Interactive Setup** (`setup.py`) - User-friendly installation
  - Yes/no prompts with alternatives if declined
  - OS detection (macOS, Linux, Windows)
  - Automatic .env configuration
  - Ollama setup with model pulling
  - Test suite verification
  - Helpful warnings and notes for skipped steps

#### Code Quality Guardrails
- **Guardrails System** (`jarvis/classes/guardrails.py`)
  - Manifesto principle violation detection
  - Documentation, simplicity, testing, security, style checks
  - Confidence scoring with severity weights
  - Low confidence flagging with tactical advice

- **Collaboration Guide** (`collab_guide.md`)
  - 10 Manifesto Coding Principles
  - Zero-trust architecture guidelines
  - Offline-first design principles
  - WCAG 2.1 AA accessibility standards
  - Feature flag documentation

#### Semantic Code Search
- **SemanticCodeSearch** (`jarvis/unified_search.py`)
  - TF-IDF based code search with dynamic thresholding
  - Code pattern tokenization (functions, classes, imports)
  - CamelCase identifier extraction
  - Integrated into UnifiedSearch

- **dynamic_threshold()** function for adaptive search relevance

### Changed
- Extended `UnifiedSearch` with code search module
- Enhanced workflow.py with IDE chain capabilities
- Updated LSP diagnostics (existing issues unchanged)

### Fixed
- Port conflict handling in workflow restart

### Security
- Feature flags for experimental features (AETHERIUS_EXPERIMENTAL)
- Dyad disabled by default (AETHERIUS_DYAD_ENABLED=false)
- Guardrails detect hardcoded secrets

## [2.2.0] - 2025-12-12

### Added
- VT320 Terminal UI Redesign
  - 6 CSS files: terminal-theme, sidebar, messages, command-bar, toast, responsive
  - 6 JS files: sidebar, keyboard-commands, toast, message-actions, rich-content, responsive
- Responsive sidebar navigation (desktop: vertical, mobile: horizontal tabs)
- Keyboard shortcuts (Ctrl+B, Ctrl+1-9, Ctrl+K)
- 3067 tests collected with comprehensive coverage

### Changed
- Flask Blueprint integration complete (5 blueprints)
- Security audit clean (Bandit: 0 High, pip-audit: 0 vulnerabilities)

---

## Version History

| Version | Date | Highlights |
|---------|------|------------|
| 2.3.0 | 2025-12-13 | AI IDE, Setup Wizard, Guardrails |
| 2.2.0 | 2025-12-12 | Terminal UI Redesign, Test Suite |
| 2.1.0 | 2025-12 | PWA, Encryption, OODA Integration |
| 2.0.0 | 2025-11 | Flask Web Interface, Blueprints |
| 1.0.0 | 2025-10 | Initial CLI Release |
