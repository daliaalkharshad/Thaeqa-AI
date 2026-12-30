<p align="center">
  <img src="assets/logo.svg" alt="ذائقة logo" width="480">
</p>

# ذائقة (Tha'iqa) — myBook AI

A multi-agent AI assistant that helps readers find books, checks whether a title may suit the reader's age, and gives a short spoiler-free overview.

## Project Overview

**Problem.** New readers often discover books through social media. Popular books may not match their interests, reading level, age or Islamic values. Spoilers and misleading information waste time and money, and AI tools can reproduce protected content.

**Goal.** Help readers choose books using public metadata and legal safeguards, without revealing plot twists or reproducing protected books. When evidence is missing, suitability is reported as unknown.

**Services**
- **Discover Books:** leave the title blank to get up to 3 potential matches.
- **Check a Book:** enter a title (and optionally an author) to assess it against your age, preferences and content boundaries.

**Target users:** beginner readers, book enthusiasts, Muslim readers with content preferences, and parents.

**Audience policy** (a project rule, not a legal definition):

| Age | Audience |
|---|---|
| Under 12 | Children |
| 12–18 | Young adult |
| Over 18 | Adult / general |

## Project Structure

```
.
├── README.md
├── assets/
│   └── logo.svg
└── myBook_AI_Simple2.ipynb
```

Inside the notebook:

| Steps | Content |
|---|---|
| 1–3 | Install, imports, LLM and JSON helper |
| 4 | Shared state and logging |
| 5 | Input validation and security guardrails |
| 6 | Google Books tool |
| 7 | Saudi copyright RAG |
| 8 | The five agents |
| 9–10 | Routing, retries, output security, LangGraph |
| 11 | Reader inputs |
| 12–15 | Demos: invalid input, security, normal use, failures |
| 16 | Security logs |

## Architecture Diagram

```mermaid
flowchart TB
    U[Reader input] --> IS[Input Security]
    subgraph G[LangGraph workflow and shared BookState]
        IS --> PA[Reader Profile Agent]
        PA --> RA[Research Agent]
        RA --> RC[Recommendation Agent]
        RC --> CA[Copyright Compliance Agent]
        CA --> RV[Reviewer Agent]
        RV --> OS[Output Security]
    end
    OS --> R[Final response]
    LLM[(Groq LLM<br/>gpt-oss-120b)] -.-> PA & RC & CA & RV
    GB[(Google Books API)] -.-> RA
    LAW[(Saudi copyright notes<br/>TF-IDF)] -.-> CA
    G -.-> LOG[(Security logs)]
```

## Workflow

```mermaid
flowchart TD
    S([Start]) --> I{Input valid and safe?}
    I -- No --> F[Output Security]
    I -- Yes --> P[Reader Profile]
    P -- Copy request --> C[Copyright Check]
    P -- Title given --> RS[Research: exact title]
    P -- No title --> RD[Research: discovery]
    RS -- Found --> REC[Recommendation]
    RD -- Found --> REC
    RS -- Not found, ambiguous or error --> F
    RD -- No books or error --> F
    REC -- Draft --> C
    REC -- No eligible books --> F
    C -- ALLOW --> V{Reviewer passes?}
    C -- REVISE, retries < 2 --> T[Retry]
    C -- BLOCK, UNCERTAIN or no retries --> F
    V -- Yes --> F
    V -- No, retries < 2 --> T
    V -- No retries left --> F
    T --> REC
    F --> E([End])
```

1. **Input Security** validates each field, blocks prompt injection and secrets, and masks emails and Saudi mobile numbers.
2. **Reader Profile** sets the age group and mode, and creates search terms.
3. **Research** reads metadata from Google Books.
4. **Recommendation** ranks matches, or assesses the requested title.
5. **Copyright Compliance** checks the draft against retrieved legal notes.
6. **Reviewer** checks accuracy, suitability claims and spoilers. A rejected draft is revised at most twice.
7. **Output Security** releases only approved drafts; otherwise it returns a safe message.

## Agents and Their Roles

| Agent | Role | Uses |
|---|---|---|
| Reader Profile | Builds the reader profile and detects copying requests | LLM |
| Research | Searches for books or the exact title | Google Books tool |
| Recommendation | Filters and ranks books, or assesses one title | LLM + Python rules |
| Copyright Compliance | Returns ALLOW, REVISE, BLOCK or UNCERTAIN | LLM + RAG |
| Reviewer | Self-critique for unsupported claims and spoilers | LLM |

Input and output security are Python nodes, not agents. No coordinator agent is needed.

## Technologies & AI Tools Used

- **Python** on **Google Colab**
- **LangGraph** for orchestration and conditional routing
- **LangChain + Groq** (`openai/gpt-oss-120b`, temperature 0)
- **Google Books API** for book metadata
- **RAG** with scikit-learn (TF-IDF and cosine similarity)
- **pandas** for log display, **requests** for HTTP
- **Reflection / self-critique** reasoning pattern

## Installation and Setup

1. Open `myBook_AI_Simple2.ipynb` in Google Colab.
2. Get a **Groq API key** and a **Google Books API key**.
3. In Colab **Secrets**, add `GROQ_API_KEY` and `GOOGLE_BOOKS_API_KEY`, and enable notebook access.
4. Run Step 1 to install the libraries:

```python
%pip -q install "langgraph>=1,<2" "langchain-groq>=1,<2" requests scikit-learn pandas
```

Never put API keys in the code or enter confidential information.

## How to Run

1. In Step 3, set `RUN_LIVE_TESTS = True`.
2. Run all cells in order.
3. Run your own request:

```python
reader = {
    "age": 15,
    "genre": "Fantasy",
    "reading_level": "beginner",   # beginner / intermediate / advanced / any
    "interests": "Magic and friendship",
    "max_pages": 300,              # optional
    "avoid_content": "Strong profanity",
    "values": "Respect my Islamic values",
    "book_title": "",              # blank = discover
    "book_author": "",             # optional
    "request": ""                  # optional
}
result = run_mybook(reader)
```

Or collect the fields interactively with `reader = enter_reader()`.

**Without API keys:** keep `RUN_LIVE_TESTS = False`. Input validation, injection blocking and the controlled tests in Step 15 still run.

## Limitations

- Classroom prototype; the model can still make mistakes or miss spoilers.
- Google Books categories and maturity ratings do not verify exact age or cultural suitability.
- The legal notes are a small paraphrased selection, not the full law or legal advice.

## Future Improvements

- Arabic interface and Arabic book support.
- A web or mobile app with the ذائقة identity.
- Trusted age-rating and content-warning sources.
- A larger legal corpus with embedding-based retrieval.
- Structured output validation (for example, Pydantic).
- Human-labelled evaluation for accuracy and spoilers.
- Saved reader preferences and feedback, with consent.
