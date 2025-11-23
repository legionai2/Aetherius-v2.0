# Aetherius AI Assistant

[![GitHub stars](https://img.shields.io/github/stars/Legionai1/Aetherius?style=social)](https://github.com/Legionai1/Aetherius)
[![GitHub forks](https://img.shields.io/github/forks/Legionai1/Aetherius?style=social)](https://github.com/Legionai1/Aetherius/fork)
[![Python](https://img.shields.io/badge/Python-3.10+-3776AB.svg?logo=python&logoColor=white)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE.lic)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](https://github.com/Legionai1/Aetherius/pulls)

**Version 0.05** | Privacy-focused local AI assistant framework with long-term memory simulations and multi-agent capabilities

[Installation](#installation) • [Usage Guide](https://www.libraryofcelsus.com/research/aetherius-usage-guide/) • [Discord](https://discord.gg/pb5zcNa7zE) • [Changelog](#changelog)

---

## Mission

**Aetherius empowers complete data sovereignty through local AI processing.** Built for users who demand privacy without compromising functionality, Aetherius operates entirely on your hardware with support for local LLMs (Oobabooga, KoboldCpp, AetherNode) or optional cloud endpoints (OpenAI, Anthropic). Your conversations, memories, and data never leave your control.

---

## Features

### 🔒 Privacy & Security
- **100% Local Operation** – All processing on your hardware; zero cloud dependencies
- **Local LLM Support** – AetherNode, Oobabooga, KoboldCpp, or optional OpenAI/Anthropic
- **Private Memory Storage** – Qdrant vector database stores memories locally
- **Offline Capable** – Full functionality without internet connectivity

### 🧠 Long-Term Memory Simulations
Aetherius implements sophisticated memory systems inspired by human cognition:

- **Implicit Memory** – Short-term contextual awareness from internal processing
- **Explicit Memory** – Factual knowledge with semantic search capabilities
- **Episodic Memory** – Timestamped interaction summaries for temporal context
- **Flashbulb Memory** – Significant events and long-term goals extracted periodically
- **Knowledge Domains** – Organized memory categorization for efficient retrieval

### 🤖 Multi-Agent Framework
Create specialized sub-agents for complex tasks:

- **Web Scraping & Search** – DuckDuckGo integration with external resource database
- **File Processing** – EPUB, PDF, TXT, PNG, JPG, MP4, MKV, FLV, AVI support
- **Photo Analysis** – GPT-4 Vision integration for image understanding
- **Custom Python Scripts** – Trigger external scripts as agent tools

### ⚙️ Agent Loop Architecture
Aetherius uses a sophisticated processing pipeline:

| Stage | Function |
|-------|----------|
| **Input Expansion** | Enhances user input with conversation history for context |
| **Knowledge Domain Extraction** | Selects relevant memory categories for search |
| **Semantic Term Separation** | Breaks input into synonymous terms for nuanced matching |
| **Inner Monologue Generation** | Reflects on past experiences and database searches |
| **Intuition Generation** | Creates action plan based on memories (auto chain-of-thought) |
| **Master Tasklist Generation** | Identifies asynchronous sub-agent tasks |
| **Sub-Agent Execution** | Delegates tasks to specialized agents |
| **Memory Consolidation** | Stores new memories with knowledge domain assignment |

### 🛠️ Tools & Integrations
- **Voice Input/Output** – Whisper, gTTS, Eleven Labs, Bark TTS support
- **Discord Bot** – Ngrok-powered public bot with automatic launch
- **Character Cards** – Character Card V2 format support
- **Llama 3 Formatting** – Native support for Llama 3 models
- **Multi-Host API** – Flexible endpoint configuration for different backends

---

## Screenshots

![Aetherius UI Example](http://www.libraryofcelsus.com/wp-content/uploads/2024/02/Aetherius_Example.png)
*Terminal interface showing conversation with memory context*

---

## Installation

### Prerequisites
- **Python 3.10.6** ([Download](https://www.python.org/downloads/))
- **Qdrant Vector Database** ([Installation Guide](https://qdrant.tech/documentation/quick-start/))
- **Git** for cloning repository

### Quick Start

1. **Clone the repository:**
   ```bash
   git clone https://github.com/Legionai1/Aetherius.git
   cd Aetherius
   ```

2. **Install dependencies:**
   ```bash
   # Windows
   install_aetherius_requirements_windows.bat
   
   # Linux/macOS
   pip install -r requirements.txt
   ```

3. **Configure API settings:**
   Edit `API_Settings.json` with your preferred LLM backend:
   ```json
   {
     "API": "Oobabooga",
     "Oobabooga_URL": "http://localhost:5000",
     "OpenAI_API_Key": "your-key-here"
   }
   ```

4. **Set up Qdrant database:**
   ```bash
   # Follow Qdrant installation: https://qdrant.tech/documentation/quick-start/
   # Default: http://localhost:6333
   ```

5. **Launch Aetherius:**
   ```bash
   # Windows UI Mode
   run_windows_aetherius_client_ui.bat
   
   # Terminal Mode
   run_windows_aetherius_terminal_mode.bat
   # OR
   python Aetherius_Terminal_Mode.py
   
   # API Server with Discord Bot
   python Aetherius_API_Server.py
   ```

### Local LLM Setup (Optional)

**AetherNode (Llama.cpp):**
```bash
# Windows
install_aethernode_windows.bat
run_aethernode_server_windows.bat

# Linux
run_aethernode_server_linux.sh
```

**Oobabooga Text-Generation-WebUI:**
- Follow [Oobabooga installation guide](https://github.com/oobabooga/text-generation-webui)
- Set URL in `API_Settings.json`

**KoboldCpp:**
- Download from [KoboldCpp releases](https://github.com/LostRuins/koboldcpp/releases)
- Configure endpoint in settings

---

## Usage

### Memory Modes

Aetherius offers flexible memory management:

- **Auto Mode** – Aetherius autonomously uploads memories
- **Manual Mode** – You control when memories are saved
- **Forced Mode** – Always uploads all memory types
- **Training Mode** – Granular control over each memory type
- **Agent Mode** – Activates sub-agent framework for complex tasks

### Commands

```bash
# Chat with Aetherius
/chat "Your message here"

# Search external resources (web/files)
/search "quantum computing"

# Process files into knowledge base
/process_file path/to/document.pdf

# Analyze images
/analyze_image path/to/photo.jpg

# Memory management
/consolidate_memories  # Merge short-term into long-term
/search_memories "topic"  # Query memory database
```

### Discord Bot

If a valid Discord token is detected in `API_Settings.json`, the bot launches automatically via Ngrok:

```json
{
  "Discord_Token": "your-discord-bot-token",
  "Use_Ngrok": true
}
```

---

## Architecture

### Technology Stack

| Component | Technology |
|-----------|-----------|
| **Vector Database** | Qdrant (local deployment) |
| **LLM Backends** | Oobabooga, KoboldCpp, AetherNode, OpenAI |
| **Voice/TTS** | Whisper, gTTS, Eleven Labs, Bark |
| **File Processing** | PyMuPDF (PDF), EbookLib (EPUB), PIL (images), FFmpeg (video) |
| **Web Framework** | Flask (API server) |
| **Discord Integration** | discord.py + Ngrok |

### Memory Database Structure

Aetherius uses Qdrant collections for each memory type:
- `implicit_memory` – Recent context from internal processing
- `explicit_memory` – Long-term factual knowledge with domains
- `episodic_memory` – Timestamped conversation summaries
- `flashbulb_memory` – Significant events and goals

---

## Development Status

**Current Version:** 0.05 (June 2024)

**⚠️ Experimental Software:** Aetherius is in active development. Expect bugs and breaking changes. If you find a stable version you like, create a fork or backup.

**Known Issues:**
- Prompting techniques need refactoring for modern LLMs
- Some features may not work with all LLM backends
- UI responsiveness varies across different systems

**Refactoring in Progress:**
The codebase is being separated into individual repositories for maintainability:
- [LLM File Parser](https://github.com/libraryofcelsus/LLM_File_Parser)
- [Hierarchical RAG Chatbot](https://github.com/libraryofcelsus/Hierarchical_RAG_Chatbot)
- [Agentic RAG](https://github.com/libraryofcelsus/Agentic_RAG)
- [Long-Term Memory Chatbot](https://github.com/libraryofcelsus/Long_Term_Memory_Chatbot)

---

## Roadmap

### Completed (v0.05)
- ✅ Llama 3 formatting support
- ✅ KoboldCpp integration
- ✅ Character Card V2 support
- ✅ Improved Oobabooga API compatibility
- ✅ Discord bot with Ngrok
- ✅ GPT Vision for image analysis
- ✅ TTS integration in UI
- ✅ Web scrape and file processing tools

### In Progress
- 🔄 Internal prompts refactoring for modern LLMs
- 🔄 Improved documentation and examples
- 🔄 Code modularization into separate repos

### Planned
- 📋 Book summarization tool
- 📋 Dataset generation utilities
- 📋 Enhanced UI/UX improvements
- 📋 Additional LLM backend support

---

## Contributing

Contributions welcome! Please:

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature`
3. Test thoroughly (this is experimental software)
4. Submit a pull request with detailed description

---

## Resources

- **Documentation:** [Aetherius Usage Guide](https://www.libraryofcelsus.com/research/aetherius-usage-guide/)
- **Support:** [Discord Server](https://discord.gg/pb5zcNa7zE)
- **Creator:** [LibraryofCelsus.com](https://www.libraryofcelsus.com)

---

## License

MIT License – see [LICENSE.lic](LICENSE.lic) for details.

You are free to use, modify, and distribute Aetherius for any purpose. The software is provided "as is" without warranty.

---

## Changelog

### Version 0.05 (June 2024)
- Added Llama 3 formatting
- Added KoboldCpp support
- Updated Oobabooga API implementation
- Added Character Card V2 support
- Fixed image processing bugs
- Started code refactor for modern LLM compatibility

### Version 0.04 (April 2024)
- Added new API script with Discord bot integration
- Implemented Ngrok for public-facing URLs
- Fixed image processing bugs

### Version 0.03 (February 2024)
- Added GPT Vision support in UI
- Integrated TTS functionality
- Added webscrape and file process tools to UI

### Version 0.02 (January 2024)
- Experimental updated UI
- Enhanced agent mode with explicit memory search
- Random forest approach for memory retrieval
- Fixed knowledge domain selection bugs

---

<div align="center">

**Aetherius** – Privacy-first AI assistant with complete data sovereignty

[Get Started](#installation) • [Documentation](https://www.libraryofcelsus.com/research/aetherius-usage-guide/) • [Discord](https://discord.gg/pb5zcNa7zE)

Built by [LibraryofCelsus](https://www.libraryofcelsus.com)

</div>
