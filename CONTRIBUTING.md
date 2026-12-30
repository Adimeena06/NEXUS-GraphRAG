# Contributing to NEXUS GraphRAG

Thank you for your interest in contributing to NEXUS GraphRAG!

NEXUS GraphRAG is an experimental research and engineering project focused on multilingual retrieval, knowledge graphs, and adaptive RAG architectures.

Contributions, bug reports, documentation improvements, and research discussions are welcome.

## 1. Getting Started

### Requirements

- Python 3.11
- Git
- Neo4j Aura or a compatible Neo4j instance
- Qdrant Cloud or a compatible Qdrant instance
- Google Gemini API key

### Setup

Clone the repository:

```bash
git clone https://github.com/Adimeena06/NEXUS-GraphRAG.git
cd NEXUS-GraphRAG
```

Create a virtual environment:

```bash
cd backend
python -m venv venv
```

Activate it on Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Configure environment variables:

```powershell
Copy-Item .env.example .env
```

Add your own database and Gemini credentials to the private `.env` file.

Never commit real credentials.

## 2. Development Guidelines

- Keep changes focused and maintainable.
- Follow existing project structure and naming conventions.
- Use meaningful variable and function names.
- Add documentation for significant architectural changes.
- Avoid introducing unnecessary dependencies.
- Do not commit API keys, passwords, or private configuration files.

## 3. Testing

Run Python syntax checks:

```bash
python -m compileall -q app
```

For changes involving external services, verify the relevant integration separately.

Do not assume that an integration test has passed without executing it successfully.

## 4. Pull Request Process

1. Fork the repository.
2. Create a feature branch.
3. Implement your changes.
4. Run relevant checks.
5. Commit with a descriptive message.
6. Open a pull request explaining the changes.

Suggested branch naming:

- `feature/description`
- `fix/description`
- `docs/description`
- `research/description`

Suggested commit messages:

- `feat: add multilingual retrieval`
- `fix: handle empty document chunks`
- `docs: update architecture documentation`
- `test: add retrieval unit tests`

## 5. Research Contributions

Research contributions should clearly describe:

- Research question.
- Experimental setup.
- Dataset and preprocessing.
- Baselines.
- Evaluation metrics.
- Results and limitations.

Do not submit fabricated benchmark results or unsupported performance claims.

## 6. Issues and Discussions

When reporting a bug, include:

- A clear description.
- Steps to reproduce.
- Expected behavior.
- Actual behavior.
- Relevant error messages.

Remove secrets and sensitive information before sharing logs.

## 7. Code of Conduct

Be respectful, constructive, and open to technical discussion.

Contributions should support a collaborative and inclusive engineering environment.

Thank you for helping improve NEXUS GraphRAG!
