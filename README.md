# HydraDoc: Automated Code Documentation with Local LLMs

HydraDoc is a Python script designed to automatically generate technical documentation for React components and Next.js API routes. It leverages a local Large Language Model (LLM) running via Ollama to analyze source code and produce well-structured Markdown documentation.

## 📜 Project Overview

The main purpose of HydraDoc is to streamline the documentation process for developers, especially when working on personal projects or onboarding new team members. By using a local LLM, it offers a private and cost-effective way to generate high-quality documentation without relying on external APIs.

### Key Features:

* **Local LLM Integration**: Connects to a local Ollama instance to run language models like Llama 3 for content generation.
* **Code Analysis**: Heuristically identifies React components and Next.js API routes based on their content and file paths.
* **Structured Prompts**: Uses detailed and structured prompt templates to guide the LLM in generating consistent and predictable Markdown output.
* **File System Navigation**: Scans the project directory for relevant files (`.js`, `.jsx`, `.ts`, `.tsx`) while ignoring specified directories (e.g., `node_modules`).
* **Markdown Output**: Saves the generated documentation as individual Markdown files, making it easy to integrate into any documentation system or Git repository.

## ⚙️ How It Works

1.  **File Discovery**: The script walks through the project directory and identifies all JavaScript/TypeScript files.
2.  **File Classification**: Each file is analyzed to determine if it's a React component or a Next.js API route.
    * A file is considered a **React component** if it contains JSX syntax and React hooks (`useState`, `useEffect`, etc.).
    * A file is identified as a **Next.js API route** if its path includes `pages/api/`.
3.  **Prompt Generation**: Based on the file type, a specific prompt template is populated with the source code. These templates instruct the LLM to follow a strict Markdown structure.
4.  **LLM Interaction**: The generated prompt is sent to the local Ollama API.
5.  **Documentation Writing**: The LLM's response, which is the formatted Markdown documentation, is then saved to a file in the `docs` directory.

## 🚀 How to Use

1.  **Setup Ollama**:
    * Make sure you have Ollama installed and running locally.
    * Pull the desired model (e.g., `ollama pull llama3:8b`).

2.  **Configure the Script**:
    * Open `HydraDoc.py` and modify the global constants as needed:
        * `LLM_MODEL`: The name of the Ollama model to use.
        * `OLLAMA_URL`: The URL of your Ollama instance.
        * `PROJECT_PATH`: The root directory of the project you want to document.
        * `IGNORE_DIRS`: A comma-separated list of directories to exclude.
        * `OUTPUT_DIR`: The directory where the documentation will be saved.

3.  **Run the Script**:
    ```bash
    python HydraDoc.py
    ```

4.  **View the Docs**: The generated Markdown files will be available in the specified `OUTPUT_DIR`.