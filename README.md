# 🎓 LangGraph College AI Assistant

A college-focused AI assistant built with **LangGraph, LangChain, RAG, FAISS, HuggingFace Embeddings, and Groq**.

The application intelligently classifies student questions into **Academic**, **Fee**, or **General** categories and routes each query through the appropriate workflow. Academic and fee-related questions use information retrieved from official college PDF documents, while general questions are answered directly by the LLM.

---

## 🚀 Features

* 🤖 **LLM-powered college assistant**
* 🧠 **LangGraph-based workflow orchestration**
* 🔀 **Conditional query routing**
* 📚 **Academic document RAG**
* 💰 **Fee structure RAG**
* 📄 PDF document loading with PyPDF
* ✂️ Document chunking with Recursive Character Text Splitter
* 🔎 Semantic search using FAISS
* 🧩 HuggingFace sentence embeddings
* ⚡ Groq LLM for classification and response generation
* 🎓 Programme-specific responses for:

  * BCA
  * BBA
  * B.Com (H)
* 💬 Streamlit chat interface
* 🔐 API key protection using environment variables / Streamlit Secrets

---

## 🏗️ Architecture

The application uses a **LangGraph StateGraph** to control the workflow.

```text
                         👤 Student
                             │
                             ▼
                    ┌─────────────────┐
                    │    Classifier   │
                    │   LLM-based     │
                    └────────┬────────┘
                             │
              ┌──────────────┼──────────────┐
              │              │              │
              ▼              ▼              ▼
        ┌───────────┐  ┌───────────┐  ┌───────────┐
        │ Academic  │  │    Fee    │  │  General  │
        │    RAG    │  │    RAG    │  │ Knowledge │
        └─────┬─────┘  └─────┬─────┘  └─────┬─────┘
              │              │              │
              ▼              ▼              │
        Academic PDF    Fee Structure       │
          Retrieval       Retrieval          │
              │              │              │
              └──────────────┼──────────────┘
                             ▼
                    ┌─────────────────┐
                    │    Response     │
                    │      LLM        │
                    └────────┬────────┘
                             │
                             ▼
                       🎓 Final Answer
```

---

## 🔄 LangGraph Workflow

The graph starts at the classifier and uses conditional edges to determine which workflow should execute.

```text
START
  │
  ▼
classifier
  │
  ├── academic ──→ academic_rag ──┐
  │                               │
  ├── fee ───────→ fee_rag ───────┤
  │                               │
  └── general ───→ general ───────┤
                                  ▼
                              response
                                  │
                                  ▼
                                 END
```

### Graph Nodes

| Node           | Responsibility                                          |
| -------------- | ------------------------------------------------------- |
| `classifier`   | Classifies the student's query                          |
| `academic_rag` | Retrieves relevant academic information                 |
| `fee_rag`      | Retrieves relevant fee information                      |
| `general`      | Handles questions that don't require document retrieval |
| `response`     | Generates the final personalized answer                 |

---

## 🧠 State

The LangGraph workflow uses a shared state:

```python
class State(TypedDict):
    programme: str
    messages: Annotated[list, add_messages]
    query_type: str
    retrieved_context: str
```

### State fields

* `programme` → Student's selected programme
* `messages` → Conversation messages
* `query_type` → `academic`, `fee`, or `general`
* `retrieved_context` → Information retrieved from the relevant documents

The `add_messages` reducer allows LangGraph to maintain the message state as the workflow executes.

---

## 📚 RAG Pipeline

The project contains two separate document retrieval pipelines.

### Academic RAG

```text
academics_handbook.pdf
        │
        ▼
   PyPDFLoader
        │
        ▼
Document Splitting
        │
        ▼
RecursiveCharacterTextSplitter
        │
        ▼
HuggingFace Embeddings
        │
        ▼
      FAISS
        │
        ▼
Academic Retriever
```

### Fee RAG

```text
fee_structure.pdf
        │
        ▼
   PyPDFLoader
        │
        ▼
Document Splitting
        │
        ▼
RecursiveCharacterTextSplitter
        │
        ▼
HuggingFace Embeddings
        │
        ▼
      FAISS
        │
        ▼
Fee Retriever
```

The retrievers return the most relevant document chunks before the final LLM generates the response.

---

## 🔎 Retrieval Configuration

Documents are split using:

```python
RecursiveCharacterTextSplitter(
    chunk_size=800,
    chunk_overlap=100
)
```

The FAISS retriever returns:

```python
search_kwargs={"k": 4}
```

meaning the system retrieves up to **4 relevant chunks** for a query.

---

## 🤖 Language Model

The project uses **Groq** with:

```text
llama-3.3-70b-versatile
```

The LLM performs two major tasks:

1. Query classification
2. Final response generation

The temperature is configured as:

```python
temperature=0.4
```

---

## 🧩 Technologies Used

| Technology             | Purpose                         |
| ---------------------- | ------------------------------- |
| Python                 | Core programming language       |
| LangGraph              | Workflow orchestration          |
| LangChain              | LLM and RAG components          |
| Groq                   | LLM inference                   |
| FAISS                  | Vector similarity search        |
| HuggingFace Embeddings | Text embeddings                 |
| PyPDF                  | PDF document loading            |
| Streamlit              | Web interface                   |
| python-dotenv          | Environment variable management |

---

## 📁 Project Structure

```text
langgraph-college-ai-assistant/
│
├── app.py
├── academics_handbook.pdf
├── fee_structure.pdf
├── requirements.txt
├── README.md
└── .gitignore
```

### Files

**`app.py`**

Main application containing the LangGraph workflow, RAG pipelines, LLM configuration, and Streamlit interface.

**`academics_handbook.pdf`**

Academic knowledge source used by the Academic RAG workflow.

**`fee_structure.pdf`**

Fee-related knowledge source used by the Fee RAG workflow.

**`requirements.txt`**

Python dependencies required to run the project.

**`.gitignore`**

Prevents sensitive and unnecessary files such as `.env`, virtual environments, and Python cache files from being committed.

---

## ⚙️ Installation

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/langgraph-college-ai-assistant.git
```

### 2. Move into the project directory

```bash
cd langgraph-college-ai-assistant
```

### 3. Create a virtual environment

```bash
python -m venv .venv
```

### 4. Activate the virtual environment

#### Windows PowerShell

```bash
.venv\Scripts\Activate.ps1
```

#### Windows CMD

```bash
.venv\Scripts\activate
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

---

## 🔐 Environment Variables

The application requires a **Groq API key**.

Create a `.env` file locally:

```env
GROQ_API_KEY=your_groq_api_key
```

**Never commit your `.env` file to GitHub.**

The `.gitignore` file is configured to exclude it.

---

## ▶️ Run Locally

Start the Streamlit application with:

```bash
streamlit run app.py
```

The application will open in your browser.

---

## ☁️ Deployment

This application can be deployed using **Streamlit Community Cloud**.

General deployment process:

```text
GitHub Repository
       │
       ▼
Streamlit Community Cloud
       │
       ▼
Install requirements.txt
       │
       ▼
Configure GROQ_API_KEY
       │
       ▼
Run app.py
       │
       ▼
🌐 Public Web Application
```

For deployment, the Groq API key should be configured using **Streamlit Secrets** rather than committing it to the repository.

---

## 🎯 Example Queries

### Academic

```text
What are the attendance requirements?
```

```text
What are the degree requirements?
```

```text
How many credits are required?
```

### Fee

```text
What is the tuition fee?
```

```text
What are the late payment charges?
```

```text
Is there a refund policy?
```

### General

```text
Hello
```

```text
What can you help me with?
```

---

## 🔮 Future Improvements

Possible future improvements include:

* 🔍 Query rewriting for better follow-up questions
* 🧠 Conversation-aware retrieval
* 📌 Source citations in generated answers
* ✅ Retrieval relevance checking
* 🔄 Retry/fallback mechanisms
* 📊 RAG evaluation and performance metrics
* 🗃️ Persistent conversation history
* 👤 User authentication
* 🧰 Tool calling
* 🤖 More autonomous agentic workflows
* 📈 Monitoring and observability

---

## ⚠️ Current Limitations

This project is designed primarily as a **learning and portfolio project** demonstrating LangGraph, RAG, and LLM-based routing.

The current architecture uses predefined routes:

```text
Academic → Academic RAG
Fee      → Fee RAG
General  → General LLM
```

It is therefore better described as a **LangGraph-powered RAG assistant with conditional routing** rather than a fully autonomous AI agent.

---

## 📌 Project Highlights

This project demonstrates practical implementation of:

```text
LLM
 │
 ├── Query Classification
 │
 ▼
LangGraph
 │
 ├── Conditional Routing
 │
 ├── Academic RAG
 │
 ├── Fee RAG
 │
 └── General Workflow
 │
 ▼
FAISS Retrieval
 │
 ▼
Context Injection
 │
 ▼
Groq LLM
 │
 ▼
Personalized Response
```

---

## 👨‍💻 Author

**Ashfaque Ahmed**

Software Engineering Student
AI / Machine Learning & Generative AI Enthusiast

---

## ⭐ If you find this project useful

Consider giving the repository a ⭐ on GitHub.
