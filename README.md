# News-Based RAG Application

A Retrieval-Augmented Generation (RAG) application that answers queries based on publicly available news articles from multiple news portals. The application uses local LLMs via Ollama and vector embeddings for intelligent document retrieval.

## Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Architecture](#architecture)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Configuration](#configuration)
- [Usage](#usage)
- [Project Structure](#project-structure)
- [How It Works](#how-it-works)
- [Supported News Sources](#supported-news-sources)

## Overview

This application demonstrates a RAG pipeline that:
1. **Scrapes** news articles from multiple news portals
2. **Processes** articles into chunks and creates vector embeddings
3. **Stores** embeddings in a vector database (Chroma)
4. **Retrieves** relevant context for user queries
5. **Generates** AI-powered answers based on the retrieved context

The application uses local LLMs (powered by Ollama) to ensure privacy and control over your data, with support for both local and remote model endpoints.

## Features

- **Multi-source News Scraping**: Automatically scrapes articles from multiple news portals
- **Vector Database**: Uses Chroma for persistent storage and efficient similarity search
- **Local LLM Integration**: Runs inference using Ollama (supports models like Qwen2.5, Qwen3, etc.)
- **Smart Chunking**: Recursive character splitting with configurable chunk size and overlap
- **Embedding-based Retrieval**: Uses semantic search to find relevant context
- **Context-aware Generation**: Generates answers based on retrieved context with system prompts
- **Configurable Temperature**: Control response creativity vs consistency
- **Duplicate Prevention**: Skips re-embedding of existing articles
- **Verbose Logging**: Optional detailed logging of the processing pipeline

## Architecture

```
User Query
    ↓
[Embedding Generation] (Ollama - nomic-embed-text)
    ↓
[Vector Database Query] (Chroma)
    ↓
[Context Retrieval] (Top-K similar results)
    ↓
[LLM Generation] (Ollama - Qwen or other model)
    ↓
Answer
```

## Prerequisites

- **Python 3.8+**
- **Ollama**: Local LLM runtime (download from [ollama.ai](https://ollama.ai))
- **Ollama Models**: 
  - `nomic-embed-text` (for embeddings)
  - `qwen2.5:3b` or `qwen3:4b-q4_K_M` (for generation) or any compatible model

## Installation

### 1. Clone or Download the Repository

```bash
git clone https://github.com/Prasun-Shiwakoti/News-Based-RAG-Application
cd News_Based_RAG
```

### 2. Create a Virtual Environment (Recommended)

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Set Up Ollama

Download and install Ollama from [ollama.ai](https://ollama.ai), then pull the required models:

```bash
ollama pull nomic-embed-text
ollama pull qwen2.5:3b or ollama pull qwen3:4b-q4_K_M
```

## Configuration

Edit `main.py` to configure:

```python
# Local inference settings
localhost_endpoint = "http://localhost:11434"
local_model = "qwen2.5:3b"

# Remote inference settings (optional)
remote_endpoint = "172.16.8.170"  # IP or hostname of remote Ollama server
remote_model = "qwen3:4b-q4_K_M"

# RAG Pipeline settings
rag_app = RAG_App(
    chunk_size=200,           # Size of text chunks for embeddings
    chunk_overlap=50,         # Overlap between chunks for context continuity
    json_path="news_articles.json",  # Path to scraped articles
    generation_model=remote_model,   # Model for answer generation
    verbose=False,            # Enable detailed logging
    model_endpoint=remote_endpoint   # Ollama endpoint
)
```

## Usage

### Step 1: Scrape News Articles

```bash
python scraper.py
```

This generates `news_articles.json` with articles from supported news portals.

### Step 2: Run the Application

```bash
python main.py
```

Once running, the application will:
1. Load the scraped articles
2. Build/update the vector database
3. Start an interactive query loop

### Step 3: Ask Questions

```
Enter your question (or 'exit' to quit): What are the latest political developments?
```

The application will:
- Find relevant articles matching your query
- Generate an answer based on the context
- Optionally display the retrieved context

### Example Queries

- "What are the latest news about politics?"
- "Tell me about recent economic developments"
- "What happened in the government today?"

## Project Structure

```
News_Based_RAG/
├── main.py                 # Entry point - configures and runs the RAG app
├── rag_pipeline.py        # Core RAG pipeline implementation
│   ├── RAG_Pipeline       # Backend pipeline logic
│   └── RAG_App            # User-facing interface
├── scraper.py             # News article scraper for multiple portals
├── utility_functions.py   # Helper functions (hashing, embeddings check)
├── requirements.txt       # Python dependencies
├── news_articles.json     # Scraped articles (generated)
├── chroma/                # Vector database storage
│   └── chroma.sqlite3     # Persistent embeddings
├── genai-ollama/          # Virtual environment (if used)
└── README.md              # This file
```

## How It Works

### 1. **Scraping** (`scraper.py`)
- Fetches article titles and URLs from news portals
- Downloads full article content
- Stores in JSON format with metadata (title, portal name)
- Handles errors gracefully with timeouts

### 2. **Embedding & Storage** (`rag_pipeline.py`)
- Splits articles into chunks using `RecursiveCharacterTextSplitter`
- Generates embeddings using `nomic-embed-text` model
- Stores embeddings in Chroma with metadata
- Avoids duplicate embeddings

### 3. **Query Processing**
- Converts user query to embedding
- Performs similarity search in vector database
- Retrieves top-K most relevant chunks with metadata

### 4. **Answer Generation**
- Creates a prompt with retrieved context and user query
- Uses LLM to generate coherent answer
- System prompt guides response quality
- Temperature set to 0.2 for focused, consistent answers

## Supported News Sources

The scraper currently supports:

- **Kathmandu Post** (Politics section)
- **Online Khabar** (Political section)
- **Setopati** (Political section)
- **Nepal Press** (Political section)

New sources can be added by implementing scraper functions following the existing pattern in `scraper.py`.



