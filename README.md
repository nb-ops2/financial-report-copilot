# Financial Report Copilot

Ask questions in plain language about a bank's annual report and get a short answer with the source page.

The case study is the public 2025 annual report of BGL BNP Paribas (111 pages, in French). The system scores **9/12 on questions that were not used for tuning**. Its known failure modes are listed below.

> Personal project based on a public document. Not affiliated with or endorsed by the bank.

## 1. Problem

Analysts look up figures in long reports by hand. A general-purpose LLM is not a safe shortcut: it can return a plausible figure with the wrong year, unit or scope.

| Requirement | Design consequence |
| --- | --- |
| Every figure must be traceable | Each indexed block keeps its page number, and answers cite it |
| A missing answer is better than a wrong one | The model must say when the information is absent |
| Quality must be measured | Tuning questions and test questions are kept separate |

## 2. Architecture

```mermaid
flowchart LR
    A[PDF report] --> B[Extraction]
    B --> C[Block index]
    C --> D[BM25 search]
    C --> E[Semantic search]
    D --> F[Interleaved top 10]
    E --> F
    F --> G[LLM with business rules]
    G --> H[Answer with page]
```

Each module has a single responsibility, so extraction, retrieval and generation can be tested and replaced separately.

| Module | Responsibility |
| --- | --- |
| `extraction.py` | Detects tables and turns each row into a self-contained statement |
| `construire_base.py` | Cleans and chunks the text, then builds the index with page metadata |
| `recherche.py` | Runs BM25 and semantic search, merges the results, reports the rank of a target block |
| `rag.py` | Builds the prompt, applies the business rules, calls the LLM |
| `evaluer.py` | Runs a question set and exports the answers for manual grading |

## 3. Engineering decisions

### Turn table rows into statements

Plain text extraction separated figures from their labels and years. Table detection found 101 tables. Rows from simple tables are now indexed with their unit, section and column headers:

```text
Page 33 | En millions d'euros | TOTAL ACTIF | 31 décembre 2025 : 64.599,1 | 31 décembre 2024 : 63.072,0
```

Tables with merged headers are kept whole. Table detection crashed on two pages, which are indexed as text only.

### Keep chunks within the embedding model's limit

The embedding model reads at most 128 tokens and silently ignores the rest. Text is therefore split into 400-character chunks with an 80-character overlap. The index holds about 1,900 blocks.

### Replace rank fusion with interleaving

The first version merged both searches with Reciprocal Rank Fusion and found the right block in the top 5 for only 1 of 3 diagnostic questions. Checking each search separately showed why:

| Target row | Semantic rank | BM25 rank |
| --- | --- | --- |
| Total assets | 447 | 1 |
| Net banking income | 272 | 3 |
| Operating expenses | 582 | 3 |

A block ranked 50th in both lists could outscore a block ranked 1st in only one. Results are now interleaved, so each method keeps guaranteed places. With 10 blocks, all 3 targets were retrieved.

### Write business rules into the prompt

Two models were compared on 9 questions about a short fictional text, before and after adding three rules: the cost-to-income formula, points versus percentages, and correcting false premises.

| Model | Before | After |
| --- | --- | --- |
| `gpt-oss-120b` | 7/9 | 9/9 |
| `gpt-oss-20b` | 4/9 | 9/9 |

Clarifying the business rules helped more than changing the model. The 120B model was kept because it was more reliable without them.

### Prefer tables to free text

One answer gave total assets as net banking income. The right table row had been retrieved, but the model used a key-figures page whose labels and values had been scrambled during extraction. Blocks now carry their type, and the prompt gives priority to tables for figures.

## 4. Evaluation

| Question set | Purpose | Score |
| --- | --- | --- |
| Tuning set, 9 questions | Find and fix errors | 6/9, then 9/9 |
| **Test set, 12 questions** | **Final measure, run once** | **9/12 (75%)** |

An answer counts as correct only if the figure, unit, year and scope are all right. The test set covers figures, calculations, a chart, a false premise and a question with no answer in the report.

| Test failure | Observed behaviour | Cause |
| --- | --- | --- |
| Inflation forecast | Said the information was absent | Table not detected |
| Value shown in a chart | Said the information was absent | Chart labels separated from values |
| False premise on total assets | Rejected the premise but used non-consolidated accounts | Accounting scope missing from most blocks |

No figure was made up in the 12 test answers. The third failure is the most serious, because it cites real figures from the wrong scope.

**How far to trust this score:** the test set is small and was graded by hand by the author. Some of its questions use figures already seen during development. The score is an indication, not a production benchmark.

## 5. Recommendation

The tool is suited to a **supervised pilot**: it speeds up the search, and an analyst checks the cited page before using a figure. It should not feed a report automatically.

- **Cost:** about $213 a year for 50 analysts asking 20 questions a day over 220 days. This assumes 2,500 input and 200 output tokens per question, at December 2026 list prices.
- **Confidentiality:** excerpts are sent to an external API, so only public documents should be used in this version.
- **Vendor dependency:** the first API provider tried no longer included API access in its free plan, so the project moved to another one. The client uses an OpenAI-compatible interface, which limits the cost of switching.

## 6. Limitations and next steps

- [ ] Label every block with its accounting scope. The non-consolidated pages are currently hard-coded for this report.
- [ ] Recover undetected tables and chart values
- [ ] Test a stronger embedding model and a reranker on a larger question set
- [ ] Test the pipeline on a second report
- [ ] Add automated tests, a REST API, a Docker image and usage logs

## 7. Run it

Requires Python 3.12 and a Groq API key.

```bash
pip install -r requirements.txt
echo "GROQ_API_KEY=your_key" > .env
```

Save the annual report as `data/rapport.pdf`, then run:

```bash
python construire_base.py   # build the index
python rag.py               # ask the sample questions
python evaluer.py           # run the evaluation
```

Delete `data/vecteurs.npy` whenever the index is rebuilt, so that the embeddings are recalculated.

**Stack:** Python, PyMuPDF, Sentence Transformers, BM25, NumPy, OpenAI-compatible LLM API
