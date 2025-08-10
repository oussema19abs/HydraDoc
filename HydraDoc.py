import os
import re
import requests
from typing import List, Dict, Any


PROJECT_PATH = "."

LLM_MODEL = "llama3:8b"

OLLAMA_URL = "http://127.0.0.1:11434"

IGNORE_DIRS = "node_modules,.next,.git,dist,build,public,docs"

OUTPUT_DIR = "docs"

COMPONENT_PROMPT_TEMPLATE = """
You are an expert Senior React Developer writing technical documentation for a new team member.
Analyze the following React component code and provide a detailed breakdown in Markdown format.
**DO NOT** include the original code in your response or any conversational introduction. Just provide the documentation.
Your output **MUST** follow this exact structure:

### Component: `{file_path}`

**1. Purpose & Responsibility:**
- A concise, one-sentence summary of what this component does.
- A bulleted list of its key responsibilities.

**2. Props Interface:**
- A Markdown list describing the props (`Prop Name`, `Type`, `Required`, `Description`). If no props, state "This component does not accept any props."

**3. State Management:**
- Describe any internal state managed by `useState` or `useReducer` and data fetching logic (`useEffect`, etc.). If none, state "This component is stateless."

**4. Interactions & Side Effects:**
- Explain what the component does when a user interacts with it (e.g., button clicks, form submissions).
- Detail any side effects, such as API calls made via `useEffect` or event handlers.

**5. Child Components & Props:**
- Analyze the JSX returned by the component. List any other custom components it renders.
- For each child component, create a sub-list detailing the props being passed to it.
- **Example:**
  - Renders `<Button>` with the following props:
    - `label`: (string) Hardcoded to "Submit".
    - `onClick`: (function) Passes the `handleSubmit` function.
- If it renders no other components, state "This component does not render any other custom components."

---
Here is the code:
{code}
"""

API_ROUTE_PROMPT_TEMPLATE = """
You are an expert Senior Backend Developer documenting a Next.js API route.
Analyze the following API route code and provide a detailed breakdown in Markdown format.
**DO NOT** include the original code in your response or any conversational introduction. Just provide the documentation.
Your output **MUST** follow this structure:
### API Route: `{file_path}`
**1. Endpoint & Purpose:**
- `HTTP Method`: The HTTP method used (e.g., `GET`, `POST`).
- `Purpose`: A concise, one-sentence summary of what this endpoint does.
**2. Request Details:**
- `URL Parameters`: Describe any dynamic route parameters (e.g., `[id]`).
- `Query Parameters`: A Markdown table of expected query parameters.
- `Request Body`: Describe the expected JSON body structure for `POST`/`PUT`/`PATCH` requests.
**3. Response Details:**
- `Success Response (200 OK)`: Describe the structure of the JSON data returned on a successful request.
- `Error Responses`: List potential HTTP error statuses (e.g., `400`, `404`, `500`) and the reasons they might occur.
---
Here is the code:
{code}
"""

def generate_response(prompt: str) -> str:
    """Sends a prompt to the local Ollama LLM and gets a response."""
    print(f"🧠 Sending prompt to LLM ({LLM_MODEL})...")
    try:
        response = requests.post(
            f"{OLLAMA_URL}/api/generate",
            json={"model": LLM_MODEL, "prompt": prompt, "stream": False},
            timeout=120
        )
        response.raise_for_status()
        response_data = response.json()
        return response_data.get("response", "").strip()
    except requests.exceptions.RequestException as e:
        print(f"❌ Error connecting to Ollama: {e}")
        return f"Error: Could not get a response from the LLM. Ensure Ollama is running and the model '{LLM_MODEL}' is available."


def is_component(content: str) -> bool:
    """Heuristically determines if a file is a React component."""
    return bool(re.search(r'return\s*\(?\s*<', content)) and ('React' in content or 'useState' in content or 'useEffect' in content or 'props' in content or 'jsx' in content)

def is_api_route(file_path: str) -> bool:
    """Determines if a file is a Next.js API route."""
    return 'pages/api/' in file_path.replace('\\', '/')

def find_project_files(project_path: str, ignore_dirs: List[str]) -> List[str]:
    """Finds all relevant JS/TS/JSX/TSX files in the project."""
    project_files = []
    valid_extensions = ('.js', '.jsx', '.ts', '.tsx')
    for root, dirs, files in os.walk(project_path):
        dirs[:] = [d for d in dirs if d not in ignore_dirs]
        for file in files:
            if file.endswith(valid_extensions):
                project_files.append(os.path.join(root, file))
    return project_files

def analyze_file(file_path: str) -> Dict[str, Any]:
    """Reads a file and determines its type and content."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
    except Exception as e:
        print(f"⚠️  Could not read file {file_path}: {e}")
        return None

    file_type = 'unknown'
    if is_api_route(file_path):
        file_type = 'api'
    elif is_component(content):
        file_type = 'component'
        
    return {"path": file_path, "type": file_type, "content": content}

def write_docs(documentation: Dict[str, str], output_dir: str):
    """Writes the generated documentation into markdown files in a single folder."""
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    print(f"\n✍️ Writing documentation files to '{output_dir}'...")
    for file_path, doc_content in documentation.items():
        relative_path = os.path.relpath(file_path, PROJECT_PATH)
        doc_filename = relative_path.replace(os.path.sep, '_').replace('.tsx', '.md').replace('.ts', '.md').replace('.jsx', '.md').replace('.js', '.md')
        
        doc_filepath = os.path.join(output_dir, doc_filename)
        with open(doc_filepath, 'w', encoding='utf-8') as f:
            f.write(doc_content)
        print(f"   - Wrote doc for {relative_path} to {doc_filepath}")


def main():
    """Main execution function."""
    ignore_list = IGNORE_DIRS.split(',')
    
    print(f"🚀 Starting documentation generation for: {os.path.abspath(PROJECT_PATH)}")
    
    project_files = find_project_files(PROJECT_PATH, ignore_list)
    print(f"🔍 Found {len(project_files)} relevant files to analyze.")
    
    analyzed_files = []
    for file_path in project_files:
        analysis = analyze_file(file_path)
        if analysis and analysis["type"] != 'unknown':
            analyzed_files.append(analysis)

    all_docs = {}
    print("\n📄 Generating documentation for individual files...")
    for file_info in analyzed_files:
        prompt = None
        relative_path = os.path.relpath(file_info['path'], PROJECT_PATH)
        print(f"   - Analyzing {relative_path}...")
        
        if file_info['type'] == 'component':
            prompt = COMPONENT_PROMPT_TEMPLATE.format(file_path=relative_path, code=file_info['content'])
        elif file_info['type'] == 'api':
            prompt = API_ROUTE_PROMPT_TEMPLATE.format(file_path=relative_path, code=file_info['content'])
        
        if prompt:
            doc = generate_response(prompt)
            all_docs[file_info['path']] = doc

    write_docs(all_docs, OUTPUT_DIR)
    
    print(f"\n🎉 Documentation generation complete! Check the '{OUTPUT_DIR}' directory.")


if __name__ == "__main__":
    main()