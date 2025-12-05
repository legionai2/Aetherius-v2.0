# Aetherius Testing Guide

## Overview
Aetherius v2.0 includes comprehensive test coverage for high-priority AI methods including CodeAssistant, WorkflowEngine, KnowledgeManager, and tactical integrations.

## Test Suites

### High-Priority Integration Tests (`tests/test_high_priority_integration.py`)
22 tests covering core AI methods:

| Test Class | Tests | Coverage |
|------------|-------|----------|
| TestCodeAssistIntegration | 4 | OODA strategies, bug_fix, refactor, optimize, new_feature |
| TestWorkflowChainIntegration | 4 | log action, transform, tactical triggers, multi-node |
| TestKnowledgeBlockIntegration | 4 | add/query, tags, empty query, tactical match |
| TestShortcutsIntegration | 2 | tactics wisdom, unknown command |
| TestCompatIntegration | 2 | deprecated decorator, query_ai shim |
| TestTacticsSimIntegration | 4 | load dataset, RAG tactics, quotes, finetune |
| TestLLMPoolerIntegration | 2 | response scoring, empty providers |

### AI Productivity Tests (`tests/test_ai_productivity.py`)
20 tests covering productivity modules:
- CodeAssistant OODA workflows
- WorkflowEngine async execution
- KnowledgeManager SQLite operations
- Dashboard and Shell integrations

### Tactics Tests (`tests/test_tactics.py`)
10 tests covering tactical features:
- Dataset loading (50 entries)
- Fine-tuning hooks
- RAG tactics queries
- Tactical quotes
- Shortcuts (tactics/tac)

### Compatibility Tests (`tests/test_compat.py`)
11 tests covering backward compatibility:
- Deprecation warnings
- API shims
- Feature flags
- Version checks

### Auto-Setup Tests (`tests/test_auto_setup.py`)
12 tests covering dependency management:
- Python version checks
- Tool installation detection
- Hash verification security
- PATH manipulation
- Offline fallbacks
- Tactical status reporting

### Cross-Platform Tests (`tests/test_cross_platform.py`)
15 tests covering multi-OS support:
- OS detection (macOS/Linux/Windows/Unknown)
- Linux package manager detection (apt/dnf/yum/pacman)
- Platform-specific install hints
- Security warnings (sudo for Linux, Homebrew for macOS)
- OODA resolution workflow
- AETHERIUS_PLATFORM env var override
- Setup report platform info

### Coverage Boost Tests (`tests/test_coverage_boost.py`)
56 tests for comprehensive module coverage:
- **Workflow Engine**: init, create_workflow, execution_log, tactical_trigger
- **Timer Module**: start_timer, timer_status, pomodoro, get_stats

### Coverage Boost 80% Tests (`tests/test_coverage_boost_80.py`)
37 tests targeting high-priority modules:
- **Storage Module**: ConnectionPool init, get_connection, StorageManager CRUD, tool_call
- **SaveManager Module**: init, set/get, dirty_flag, force_save, callbacks
- **Workflow Module**: init, create/list, tactical_advice, ooda_execute
- **Handlers Module**: import, patterns, callable
- **Encryption Library**: encrypt/decrypt roundtrip, generate_key, manager JSON
- **Key Manager**: get_or_create, generate, store/load
- **Utils Module**: load_memory, get_key, retry decorator
- **Logger Module**: get_logger, info logging
- **Compat Module**: get_track, is_personal, features
- **AutoSetup Module**: detect_os, init, tactical_status
- **Cache Module**: memoize decorator, disk cache

### Reasoning Manager Tests (`tests/test_reasoning_manager.py`)
27 tests for OODA reasoning framework:
- **Risk Assessment**: CRITICAL/HIGH/MEDIUM/LOW detection
- **Hypotheses**: Error, not_found, normal operation
- **Dependencies**: Constraint checking
- **OODA Loop**: Basic, context, high_risk, blocked, action_fn, retry
- **Meta-Prompt**: Short prompt, context, no refinement
- **Completeness**: Requirements validation
- **Workflow Integration**: ooda_execute happy path, constraints, high risk

### Session Manager Tests (`tests/test_session_manager.py`)
6 tests for persistent memory:
- save/load session, nonexistent, clear, list, persist disabled, encryption

### Zip Handler Tests (`tests/test_zip_handler.py`)
9 tests for encrypted archives:
- Threat scanning, extract/create basic, encrypted, exclusions
- **Compat Module**: deprecated decorator, feature_flag, version_check, query_ai shim
- **Utils Extended**: get_key consistency, key is bytes
- **ARM Simulation**: arm64/aarch64 detection, multiprocessing on ARM, darwin/linux simulation
- **VPN Module**: init, status
- **Weather Module**: init, get_forecast offline fallback
- **Storage Manager**: init, set/get preference, get_stats, search_conversations
- **Utils Error**: get_meme_error, format_meme_error, validate_module, log_tool_error
- **Handlers**: philosophy quote/search/log commands
- **Shell Handler**: init, is_command_safe, requires_confirmation, whitelist, execute, history

### Coverage Boost 60% Tests (`tests/test_coverage_boost_60.py`)
41 tests targeting low-coverage modules:
- **SaveManager**: key creation, init, set/get, delete, get_all, force_save, on_save callback, is_running
- **Handlers Philosophy**: quote, prompt, reflect, empty reflect, general, not match
- **Workflow Module**: node creation, engine init, create workflow, tactical advice
- **LLM Pooler Functions**: score_response empty, with keywords, call_llm unknown provider, missing key
- **Storage Paths**: connection pool init, get connection
- **Shell Handler Paths**: init, execute echo, get prompt
- **Logger Paths**: get_logger, safe_execute success/failure
- **Compat Paths**: deprecated functions, feature flag, check version
- **Utils Functions**: ask_grok offline, ask_grok valid
- **Cache Paths**: disk cache cleanup, memoize decorator
- **GPU Paths**: get_compute_device, is_gpu_available, get_gpu_info

### Cryptography Auto-Setup Tests (in `tests/test_auto_setup.py`)
6 new tests for cryptography dependency checking:
- check_cryptography installed/missing (mocked)
- run_checks includes cryptography
- ooda_resolve_package installed/offline
- get_install_hint cryptography

### 60% Target Tests (`tests/test_coverage_60_target.py`)
36 tests targeting high-impact modules (handlers.py, storage.py, save_manager.py):
- **HandlersPhilosophyCommand** (7 tests): quote, morning/evening prompts, reflect with/without text, general help, non-philosophy returns None
- **HandlersMainCommand** (7 tests): task add/done, notes list, timer pomodoro, weather forecast, habit add, briefing quick (all with proper mocking)
- **ConnectionPool** (5 tests): init, get_connection, execute, executemany, close_all
- **StorageManager** (8 tests): init, add_conversation, add_conversation_with_metadata, add_tool_call, get_stats, set/get_preference, get_preference_default
- **SaveManagerCore** (7 tests): init, set/get, delete, get_all, force_save, on_save_callback, is_running
- **SaveManagerHelpers** (2 tests): auto_save helper, get_save_manager singleton

### Final Coverage Push Tests (`tests/test_coverage_final_push.py`)
48 tests targeting 0% and low-coverage modules:
- **BlockchainAudit**: init, log_action, chain verification
- **RBACManager**: init, create_user, check_permission
- **I18nManager**: init, translate (t()), set_language, get_languages
- **IoTControl**: init, list_devices, lights_control
- **HomeAssistantHandler**: init, control_device, parse_voice_command
- **SystemMonitor**: init, get_status, alerts
- **PluginManager**: init, list_plugins
- **PrivacyControls**: init, get_settings, save_settings
- **ClipboardManager**: init, add_clip, list_history, detect_sensitivity
- **EmailDigest**: init, check_mail offline
- **MemorySearch**: init, search_conversations, conversation_stats
- **PrioritizationFramework**: init, load_features
- **AnalyticsModule**: init, log_command, get_patterns
- **FeedbackLoop**: init, submit_feedback, get_report
- **CodeAssistant**: init, strategies, code_assist with mocking
- **ConfigManager**: init, get_default
- **FederatedLearning**: init, add_noise

### Behavioral Tests (`tests/test_behavioral.py`)
45 tests targeting decision branches in critical modules:
- **Handlers Routing** (14 tests): task add/done/list, notes list, habit add/check, timer pomodoro/minutes, weather/forecast, simple mode blocking, philosophy quote/ritual
- **Shell Security** (16 tests): blocks sudo, rm -rf /, chmod 777, chained sudo, pipe to rm, /etc/passwd access, shutdown; allows safe ls/git/python; rejects unlisted commands; confirmation checks for rm/git push
- **Storage CRUD** (8 tests): preference create/read/update/default, conversation add with metadata, tool call recording, get all preferences, connection pool exhaustion
- **Vision Fallbacks** (9 tests): image not found, extract text not found, consent toggle, list screenshots empty/with files, multiprocessing fallback for analyze/extract, offline mode no AI

### 60%+ Coverage Tests (`tests/test_coverage_60.py`)
60 tests targeting low-coverage modules for 60%+ coverage:
- **TaskManager** (16 tests): add basic/high priority/recurring, list empty/grouped, complete success/already done/not found, delete success/not found, suggest priority urgent/optional/default, check recurring, all completed message
- **VoiceHandler** (16 tests): init with mic, add/remove wake word, duplicate/remove last blocked, contains wake word true/false, extract command with/without wake, listen disabled/wake detected/timeout/unknown value/request error offline/no wake word
- **PrivacyControls** (11 tests): default settings, toggle offline/unknown, get status, data wipe no confirm/protection/success, enable/disable offline, is_offline, export settings
- **ProactiveRoutine** (7 tests): start/stop monitoring, already running, suggestions for tasks/habits, set morning time valid/invalid
- **DocumentSummarizer** (6 tests): file offline/not found/success, URL offline/success/HTTP error
- **WebSearcher** (6 tests): search offline/abstract/topics/no results, quick search offline/abstract

**Coverage Results (all 60%+):**
| Module | Before | After |
|--------|--------|-------|
| tasks.py | 18% | 89% |
| voice.py | 17% | 91% |
| privacy.py | 0% | 78% |
| proactive.py | 0% | 85% |
| summarizer.py | 12% | 76% |
| websearch.py | 10% | 75% |

### Error Handling Tests (`tests/test_error_handling.py`)
18 tests covering logging and error recovery:
- Logger setup and configuration
- AETHERIUS_LOG_LEVEL environment variable
- Convenience logging functions (info, warning, error, debug)
- OODA retry decorator (success, retry, fallback, raise)
- safe_execute wrapper (success, failure, kwargs)
- Encrypted log handler writes and decryption
- Offline fallback scenarios

### Auto-Save Tests (`tests/test_auto_save.py`)
21 tests covering background auto-save, threading, and recovery:
- Set/get/delete operations
- Fernet encryption verification
- Background thread start/stop
- Interval-based saves
- Callback registration
- Environment variable configuration
- Helper functions (auto_save, auto_load)
- **Thread safety**: Concurrent writes (5 threads, 50 keys)
- **Thread safety**: Save during active writes
- **Thread safety**: Recovery from threaded saves
- Crash detection via lock file
- Backup rotation (OODA: Orient→Decide)
- Recovery restoration (OODA: Act)
- Cleanup after recovery
- User confirmation callbacks

### Multiprocessing Tests (`tests/test_multiprocessing.py`)
19 tests covering CPU pool and parallel processing:
- CPU pool singleton and shutdown management
- Process execution with timeout handling
- Parallel mapping over item lists
- Vision OCR multiprocessing with fallback
- Notes semantic search parallelization (50+ threshold)
- Vector search batch similarity (100+ threshold)
- Worker function pickling and execution

### Coverage Push v2 Tests (`tests/test_coverage_push_v2.py`)
39 tests targeting handlers negative paths and utils coverage:
- **HandlersNegativePaths** (7 tests): simple mode blocks github/password/vpn, missing briefing/timer modules, timer invalid input
- **UtilsFunctions** (4 tests): load_memory returns dict, get_key returns key, call_llm success, verify_response
- **LoggerModule** (5 tests): get_logger returns logger, same name returns same, can log info/debug/error
- **LLMPoolerUnit** (3 tests): pool_llms import, run_pool_async import, pool_llms single provider
- **KnowledgeModule** (3 tests): import, init with mock, has methods (add_block, get_block)
- **PhilosophyHandler** (7 tests): quote, morning/evening ritual, reflect with/empty text, philosophy help, non-philosophy returns None
- **CompatModule** (2 tests): import, has shims
- **WorkflowClass** (4 tests): import WorkflowEngine/WorkflowNode/NodeType, init
- **VoiceClass** (2 tests): import, init with mock
- **AuraClass** (3 tests): import, init, suggest_refinement passthrough

### Coverage Push v3 Tests (`tests/test_coverage_push_v3.py`)
34 tests targeting shortcuts, compat, and productivity modules:
- **ShortcutsModule** (9 tests): is_simple_mode true/default, expand_alias, log_usage, get_visible_commands, get_quick_help, graceful_error, handle_shortcut help/unknown
- **CompatModule** (4 tests): deprecated decorator, check_compat_version equal/higher/lower
- **BriefingModule** (2 tests): import, init with mocks
- **TasksModule** (3 tests): import, init with cipher, add_task
- **NotesModule** (2 tests): import, init with cipher
- **TimerModule** (3 tests): import, init, pomodoro
- **HabitsModule** (2 tests): import, init with cipher
- **WeatherModule** (2 tests): import, init
- **DevToolsModule** (2 tests): import profilable/CodeAssistant, CodeAssistant init
- **AnalyticsModule** (3 tests): import, init, log_event
- **FeedbackModule** (2 tests): import FeedbackLoop, init

### High-Impact Coverage Tests (`tests/test_coverage_high_impact.py`)
41 tests targeting 0% coverage modules:
- **ShellHandler** (6 tests): AetherShell/create_shell import, init, with key, factory
- **UnifiedSearch** (3 tests): import, init, has search_all method
- **VectorSearch** (1 test): import
- **UtilsError** (2 tests): import, has classes
- **SystemGpu** (1 test): import
- **SystemSync** (1 test): import
- **PrivacyDashboard** (2 tests): import, init
- **VisionModule** (2 tests): import, init with ask_grok_func
- **VoiceHandlerModule** (2 tests): import WebRTCVoiceHandler/VoiceConfig, VoiceConfig init
- **MonitoringModule** (2 tests): import, init with mocked psutil
- **IoTModule** (2 tests): import IoTControl, init
- **PluginManagerModule** (2 tests): import, init
- **AuthModule** (2 tests): import RBACManager/User/Role, init RBACManager
- **I18nModule** (2 tests): import I18nManager, init
- **AuditModule** (2 tests): import BlockchainAudit/AuditEntry, init
- **PrivacyModule** (2 tests): import PrivacyControls, init
- **LearningModule** (2 tests): import FederatedLearning/LearningUpdate, init
- **ClipboardModule** (2 tests): import, init with cipher
- **CpuPoolModule** (1 test): import PoolError
- **DashboardModule** (2 tests): import, init with mocks

### Deep Behavioral Tests (`tests/test_behavioral_deep.py`)
75 tests targeting command routing, shell security, and vector search behavior:

**Handler Command Routing (22 tests):**
- Task commands: add/done/delete/list with parameterized assertions
- Notes commands: list/add/search routing
- Timer commands: pomodoro/start/status/break
- Weather commands: current/forecast
- Habit commands: add/check/review/list
- Simple mode blocking for advanced commands
- Philosophy and briefing routing

**Shell Handler Security (11 tests):**
- Blocked patterns: sudo, rm -rf, chmod 777, /etc/passwd, shutdown
- Safe commands: ls, git, python, echo
- Confirmation requirements for rm, git push, pip install
- Execution blocking for unsafe commands
- Audit logging verification

**Shell Handler Encryption (2 tests):**
- Encrypted history roundtrip with Fernet
- Unencrypted history fallback

**Vector Search Behavior (8 tests):**
- Init without ChromaDB graceful handling
- Collection operations with mock
- Search with mock collection
- Cache decorator existence

**Philosophy Handler (8 tests):**
- Quote/ritual/reflect commands
- Empty reflection prompts
- Negative visualization and memento mori rituals

**Error Paths (4 tests):**
- Invalid task IDs
- Invalid timer minutes
- Missing module graceful handling

**Shell Additional (6 tests):**
- CD command, timeout, whitelist, blocked patterns

**Coverage Results (69%+ overall):**
| Module | Before | After |
|--------|--------|-------|
| handlers.py | 1% | 73% |
| shell_handler.py | 16% | 85% |
| vector_search.py | 0% | 92% |
| compat.py | 0% | 100% |
| Overall | 33% | 69% |

## Running Tests

### Run All Tests
```bash
python -m pytest tests/ -v
```

### Run with Coverage
```bash
python -m pytest tests/ --cov=jarvis --cov-report=html
```

### Run Specific Suite
```bash
python -m pytest tests/test_high_priority_integration.py -v
python -m pytest tests/test_ai_productivity.py -v
python -m pytest tests/test_tactics.py -v
```

### Coverage Gaps Tests (`tests/test_coverage_gaps.py`)
138 tests targeting previously untested modules:

**Handler Command Routing (55 tests):**
- Task commands: add/complete/list/delete/priority/recurring
- Note commands: add/list/search
- Timer commands: pomodoro/status/minutes
- Habit commands: add/check/stats/suggestions
- Weather commands: forecast/city
- Philosophy commands: quote/search/stoic/suggest
- IOT commands: lights/thermostat/devices/status
- VPN commands: connect/disconnect/status
- Backup commands: local/cloud/list
- Email commands: check/setup
- GitHub commands: status/PR/issues
- Password commands: setup/unlock/lock/list
- Dev commands: roadmap/add feature
- Challenge commands: daily/achievements
- A/B Testing commands: assign/analyze/list
- AI Insights commands: generate
- Curiosity commands: whatif/experiment/mashup/daily/spark
- Sample commands: tour/random/categories
- Config commands: set/get/show

**VectorSearch (35 tests):**
- Initialization with model configuration
- Document embedding and chunking
- Similarity search with thresholds
- Batch operations and multiprocessing fallback
- Collection management (create/update/delete)
- Query expansion and relevance scoring

**PluginManager (18 tests):**
- Plugin discovery and loading
- Lifecycle management (load/unload/reload)
- Hook registration and dispatch
- Error handling for invalid plugins
- Dependency resolution
- Configuration management

**Coverage Results (all 60%+):**
| Module | Before | After |
|--------|--------|-------|
| handlers.py | 18% | 71% |
| vector_search.py | 0% | 72% |
| plugin_manager.py | 0% | 100% |

## Coverage Target
- Current: 24%
- Target: 60%+
- Focus: High-priority AI methods, privacy-critical paths, command routing

## Adding New Tests
1. Create test class in appropriate file
2. Use `pytest` fixtures from `conftest.py`
3. Mock external APIs for offline testing
4. Verify no new dependencies required
