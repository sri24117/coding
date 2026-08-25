"""Part IX - Generative AI: LLMs, APIs, embeddings, RAG, LangChain, agents."""

BLOCKS = [
    ("part", "IX", "Generative AI",
     "Chapters 22\u201327 \u2022 Your differentiator tier. Expect scenario questions tied to LeadSprint and PRISE."),

    # ============================================================ CH 22
    ("h1", "Chapter 22 \u2014 LLM Fundamentals"),
    ("qa", "What actually is an LLM?",
     "A neural network trained on massive text to predict the **next token** given prior tokens. Trained on "
     "patterns rather than facts, so it can sound confident while being wrong (hallucination). Everything else \u2014 "
     "chat, code, RAG \u2014 is built on that next-token engine."),
    ("table",
     ["Term", "Meaning"],
     [
         ["Token", "Model's unit of text (~4 chars of English \u2192 1 token); pricing and limits are per token"],
         ["Context window", "Max tokens the model sees per call (prompt + completion); e.g. 128k on modern models"],
         ["Temperature", "Sampling randomness: 0 = deterministic, ~1 = creative. Use low for extraction/classification"],
         ["Top-p", "Nucleus sampling: sample from the smallest set covering p probability mass"],
         ["Embedding", "Fixed-length vector representing meaning \u2014 similar text \u2192 nearby vectors"],
         ["Hallucination", "Plausible but false output; mitigated with grounding (RAG) and validation"],
         ["Structured output", "Constraining/validating JSON responses (JSON mode, function calling, Pydantic)"],
         ["Function/tool calling", "Model returns a structured request to call your code; you execute and feed result back"],
     ],
     [0.2, 0.8]),
    ("qa", "Transformers and attention, in plain language?",
     "The transformer processes all tokens in parallel and uses **attention** to let each token weigh how relevant "
     "every other token is to it \u2014 that's how long-range dependencies (who \u201cit\u201d refers to) are captured. "
     "At 2\u20133 years experience you're expected to use this vocabulary correctly, not derive the math."),

    # ============================================================ CH 23
    ("h1", "Chapter 23 \u2014 OpenAI / Gemini APIs"),
    ("code", '''User request
   \u2192 Backend (auth, rate limit)
   \u2192 Prompt builder (system + context + user input)
   \u2192 LLM API (with timeout + retries)
   \u2192 Parse & validate output (Pydantic)
   \u2192 Store / return to application'''),
    ("b", [
        "**Prompt anatomy**: system message (role + rules), retrieved context, user message, expected output format.",
        "**Cost control**: pick the cheapest model that passes quality; cache identical prompts; trim context; set `max_tokens`.",
        "**Reliability**: timeouts, exponential backoff with jitter on 429/5xx, fallback model, circuit breaker.",
        "**Streaming** (`stream=True`) for UX on long answers \u2014 return first tokens while generating.",
        "**Validation**: treat LLM output as untrusted input \u2014 parse with Pydantic, reject/retry on schema failure.",
    ]),

    # ============================================================ CH 24
    ("h1", "Chapter 24 \u2014 Embeddings & Vector Search"),
    ("code", '''"How do I reset my password?"
      \u2192 embedding model \u2192 [0.18, -0.42, 0.07, ...]   (768\u20133072 dims)
      \u2192 stored in vector DB with metadata

query \u2192 embed \u2192 similarity search (cosine) \u2192 top-k nearest vectors'''),
    ("b", [
        "**Cosine similarity** compares direction (meaning) regardless of vector length \u2014 the standard for text embeddings.",
        "**Chunking** splits documents before embedding; similarity is per-chunk, answers cite chunk + source.",
        "Vector stores: pgvector (fits Postgres), Qdrant, Weaviate, Pinecone, Chroma (prototyping).",
        "Embeddings are **model-specific**: re-embed everything if you change models or versions.",
    ]),

    # ============================================================ CH 25
    ("h1", "Chapter 25 \u2014 RAG (Retrieval-Augmented Generation)"),
    ("code", '''Index time:
Documents \u2192 chunk (300\u2013800 tokens, 10\u201320% overlap) \u2192 embed \u2192 vector store + metadata

Query time:
User question \u2192 embed \u2192 retrieve top-k chunks (\u2248 4\u201310)
   \u2192 optional rerank \u2192 build prompt with chunks
   \u2192 LLM answers *from the given context* \u2192 cite sources'''),
    ("table",
     ["Lever", "Guidance"],
     [
         ["Chunk size", "Too small \u2192 fragments; too big \u2192 diluted relevance. Start 400\u2013600 tokens, overlap ~15%"],
         ["Retrieval count k", "Retrieve more than you use (k=10) then rerank to top 3\u20134"],
         ["Reranking", "Cross-encoder reranker reorders by true query\u2013chunk fit \u2014 big quality jump"],
         ["Metadata filtering", "Filter by tenant/date/doc-type *before* similarity search"],
         ["Hybrid search", "Keyword (BM25) + vector, combined \u2014 catches exact names/IDs vectors miss"],
         ["Grounding", "Instruct: answer only from context; say \u201cnot found\u201d otherwise \u2192 fewer hallucinations"],
         ["Evaluation", "Golden Q&A set; measure retrieval recall + answer faithfulness before/after changes"],
     ],
     [0.22, 0.78]),
    ("qa", "How did you reduce hallucinations in your RAG system?",
     "Four levers: better chunking with overlap so answers never straddle a boundary, metadata filtering by tenant "
     "and document type, a reranker over the retrieved set, and a strict \u201canswer only from the provided context, "
     "otherwise say you don't know\u201d instruction plus output validation. I evaluated with a fixed question set so "
     "each change had a before/after number."),

    # ============================================================ CH 26
    ("h1", "Chapter 26 \u2014 LangChain"),
    ("table",
     ["Component", "Role"],
     [
         ["Prompt templates", "Parameterized prompts (`{question}`, few-shot slots)"],
         ["Chat models", "Unified interface across OpenAI/Gemini/local models"],
         ["Output parsers", "LLM text \u2192 validated structs (PydanticOutputParser)"],
         ["Document loaders", "PDF/HTML/DB \u2192 Document objects"],
         ["Text splitters", "Chunking with overlap controls"],
         ["Vector stores / retrievers", "Store embeddings; fetch top-k by similarity"],
         ["Chains (LCEL)", "Compose with `|`: prompt | model | parser"],
         ["Agents + tools", "Model chooses and calls tools in a loop"],
         ["Memory", "Conversation history management (buffer/summary)"],
     ],
     [0.26, 0.74]),
    ("code", '''from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser

chain = prompt | chat_model | output_parser     # LCEL pipe
result = chain.invoke({"question": q, "context": docs})'''),
    ("qa", "When would you NOT use LangChain?",
     "For simple pipelines \u2014 a single API call with a prompt and Pydantic validation is clearer with the raw SDK "
     "and fewer dependencies. LangChain pays off when you need swappable retrievers, document pipelines, agents, "
     "or multi-model chains. I've also avoided it where the abstraction hid retries/timeouts behavior I needed to "
     "control myself."),

    # ============================================================ CH 27
    ("h1", "Chapter 27 \u2014 Agentic AI"),
    ("code", '''Goal \u2192 LLM reasons/plans \u2192 picks a tool \u2192 executes tool
  \u2192 observes result \u2192 (loop) \u2192 final answer or escalation'''),
    ("table",
     ["", "Workflow (chain)", "Agent"],
     [
         ["Path", "Fixed steps you designed", "Model decides steps at runtime"],
         ["Predictability", "High", "Lower \u2014 needs guardrails"],
         ["Best for", "Known pipelines (RAG)", "Open-ended tasks needing tool choices"],
     ],
     [0.18, 0.41, 0.41]),
    ("b", [
        "**Tool calling**: tools described with name + JSON schema; model emits structured calls; your code executes them.",
        "**State & memory**: agents need the conversation + intermediate results carried across steps.",
        "**Guardrails**: max iterations, token budget, tool allowlists, human approval for irreversible actions (sending money/SMS), logging every step.",
        "**Retries & failure**: tool errors fed back to the model; if stuck, escalate to a human \u2014 never loop silently.",
    ]),
    ("qa", "How did LangChain fit into LeadSprint?",
     "The lead-nurturing flow was mostly a **deterministic workflow** \u2014 retrieval of clinic context, prompt "
     "templating, model call, Pydantic-validated output, then WhatsApp send. LangChain gave us the glue (prompts, "
     "parsers, retriever abstraction); the state machine stayed in our own code because follow-up timing and retries "
     "had to be auditable. Agents-as-such were overkill there \u2014 that judgment is worth saying out loud."),
    ("pb",),
]
