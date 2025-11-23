# Aetherius AI Assistant

## Overview

Aetherius is a privacy-focused local AI assistant framework designed for complete data sovereignty. It operates entirely on user hardware with sophisticated memory simulation systems inspired by human cognition. The system supports both simple chatbot interactions and complex multi-agent task execution, all while maintaining 100% local processing capabilities.

The framework is built around a modular architecture with pluggable LLM backends (AetherNode, Oobabooga, KoboldCpp, or optional OpenAI/Anthropic), local vector database storage via Qdrant, and extensible sub-agent systems for specialized tasks like web scraping, file processing, and external API integrations.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Core Processing Pipeline

**Agent Loop Architecture**: The system uses a multi-stage processing pipeline for AI interactions:
- **Inner Monologue Loop**: Initial processing stage for contextual awareness
- **Intuition Loop**: Pattern recognition and semantic understanding  
- **Response Loop**: Final output generation and formatting
- **Memory Loop**: Continuous background memory consolidation and retrieval

**Rationale**: This staged approach separates concerns and allows for more nuanced AI responses by processing user input through multiple cognitive-inspired filters before generating output.

### Memory System Design

**Multi-Tiered Memory Simulation** inspired by human cognitive architecture:

1. **Implicit Memory (Short-term)**: Maintains conversational context from current session
2. **Explicit Memory (Short-term)**: Stores factual knowledge with semantic search
3. **Episodic Memory**: Timestamped interaction summaries for temporal context
4. **Flashbulb Memory**: Significant events and long-term goals extracted periodically
5. **Heuristics Database**: Bot personality traits and behavioral guidelines

**Storage**: All memories stored in Qdrant vector database with 768-dimensional embeddings
- **Pros**: Efficient semantic search, fully local storage, persistent across sessions
- **Cons**: Requires separate Qdrant server instance, memory footprint grows over time

**Rationale**: Vector-based storage enables semantic similarity search rather than keyword matching, providing more contextually relevant memory retrieval. Tiered approach mimics human memory systems for more natural interactions.

### LLM Backend Abstraction

**Pluggable Model Support** via unified API interface:
- **Local Options**: AetherNode, Oobabooga, KoboldCpp
- **Cloud Options**: OpenAI, Anthropic (optional)
- **Prompt Formatting**: Supports Llama 2, Llama 3, Alpaca, Vicuna, ChatML, User-Assistant templates

**Multi-Host Configuration**: Can distribute workload across multiple LLM hosts - primary host for main inference, secondary for memory processing, additional hosts for agent tasks.

**Rationale**: Abstraction layer allows swapping LLM providers without changing core logic. Multi-host support enables performance optimization and load balancing for complex agent workflows.

### Multi-Agent Framework

**Sub-Agent System** for specialized task execution:
- **Web Scraping Agent**: DuckDuckGo integration with async scraping
- **File Processing Agent**: Handles EPUB, PDF, TXT, images (PNG/JPG), videos (MP4/MKV/FLV/AVI)
- **Vision Agent**: GPT-4 Vision integration for image analysis
- **Custom Script Agent**: Execute external Python scripts as tools

**Agent Mode vs Chatbot Mode**:
- Chatbot: Single-pass response with memory integration
- Agent: Generates task list, delegates to specialized sub-agents, synthesizes results

**Rationale**: Separating capabilities into specialized agents allows for better error handling, parallel execution, and maintainability. Agents can be developed and tested independently.

### Interface Options

**Multiple Entry Points**:
1. **Terminal Mode** (`Aetherius_Terminal_Mode.py`): Direct async Python interface
2. **GUI Application** (`Aetherius_GUI.py`): CustomTkinter-based desktop UI with file upload, TTS, voice input
3. **Discord Bot** (`Aetherius_API_Server.py`): Discord integration with automatic ngrok tunneling
4. **Flask API Server**: RESTful API with chat completion endpoints

**Rationale**: Different interfaces serve different use cases - developers prefer terminal/API, end-users prefer GUI, community integration via Discord bot.

### Configuration Management

**JSON-Based Settings**:
- `API_Settings.json`: Discord bot token, ngrok settings, user credentials
- `chatbot_settings.json`: Model backend, memory modes, output preferences, UI customization
- `samples.json`: Pre-configured command examples for onboarding

**Character Card Support**: Optional Character Card V2 format for personality customization

**Rationale**: Externalized configuration allows non-technical users to customize behavior without code changes. Character Card support enables community-created personalities.

### Data Processing Pipeline

**File Upload System**:
- Organized by extension in `/Upload` directory
- Batch processing via extraction scripts
- Automatic vectorization and database insertion
- Supports text extraction from PDFs, EPUBs, and OCR from images

**Web Resource Database**: Scraped content stored separately for external knowledge retrieval

**Rationale**: Centralized upload directory simplifies file management. Extension-based organization makes it easy to add new file type handlers.

## External Dependencies

### Required Services

**Qdrant Vector Database**:
- Purpose: Persistent memory storage with semantic search
- Setup: Requires separate Qdrant server instance (local or cloud)
- Collections: Separate collections per user/bot for memory isolation

**LLM Inference Backend** (choose one):
- **AetherNode**: Custom inference server (recommended for local)
- **Oobabooga Text Generation WebUI**: Popular community choice
- **KoboldCpp**: Lightweight C++ inference
- **OpenAI API**: Cloud option requiring API key
- **Anthropic API**: Alternative cloud option

### Optional Services

**ngrok**: For Discord bot public URL exposure
- Configured via named tunnel "Aetherius"
- Toggle via `use_ngrok` flag in API_Settings.json

**GPT-4 Vision API**: Required for image analysis features
- Falls back gracefully if not configured

### Python Dependencies

**Core Libraries**:
- `sentence-transformers`: Text embeddings (768-dimensional vectors)
- `qdrant-client`: Vector database client
- `aiohttp`/`aiofiles`: Async HTTP and file operations
- `beautifulsoup4`: Web scraping and HTML parsing
- `discord.py`: Discord bot integration
- `flask`: API server framework

**UI Dependencies**:
- `customtkinter`: Modern GUI framework
- `tkinter`: Base GUI library

**File Processing**:
- `PyPDF2`: PDF text extraction
- `ebooklib`: EPUB parsing
- `pytesseract`: OCR for images
- `Pillow`: Image processing

**Audio** (optional):
- `gtts`: Google Text-to-Speech
- `whisper`: Speech recognition
- `sounddevice`: Audio I/O

**Rationale**: Dependencies chosen for mature ecosystems and active maintenance. Sentence-transformers provides state-of-the-art embeddings. Qdrant offers superior performance over alternatives like ChromaDB for production use.

### Third-Party Integrations

**DuckDuckGo Search**: Web search without API keys (privacy-focused)

**Discord API**: Bot integration for community deployment

**Video Processing**: ffmpeg for video file handling (system dependency)