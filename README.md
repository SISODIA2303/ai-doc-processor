# AI Document Processing Pipeline

An end-to-end CLI pipeline that accepts a folder of documents, extracts structured fields using an LLM, generates a summary per document, and writes results to a structured JSON output.

---

## Architecture
Input Folder
│
▼
[file_loader.py]      ← Scans folder, filters supported file types
│
▼
[text_extractor.py]   ← Extracts raw text from PDF or TXT
│
▼
[llm_processor.py]    ← Sends text to LLM, parses structured JSON response
│
▼
[validator.py]        ← Validates field types (dates, amounts)
│
▼
[output_writer.py]    ← Writes final results.json

---

## Tools & Libraries

| Purpose             | Library              |
|---------------------|----------------------|
| PDF text extraction | `pdfplumber`         |
| LLM inference       | `groq` (Llama 3.3 70B) |
| Environment vars    | `python-dotenv`      |
| CLI interface       | `argparse` (stdlib)  |
| Logging             | `logging` (stdlib)   |

---

## Supported Document Types

| Type     | Extracted Fields                                              |
|----------|---------------------------------------------------------------|
| Invoice  | vendor_name, invoice_date, due_date, total_amount, line_items |
| Contract | parties, effective_date, termination_date, key_obligations    |
| Report   | title, author, date, key_findings                             |
| Generic  | title, date, key_points                                       |

---

## Project Structure
ai-doc-processor/
├── docs/                  ← Input documents (PDF or TXT)
├── sample_docs/           ← Sample documents for testing
├── output/                ← Generated results.json (gitignored)
├── src/
│   ├── file_loader.py     ← Folder scanning and file routing
│   ├── text_extractor.py  ← PDF and TXT text extraction
│   ├── llm_processor.py   ← LLM prompt engineering and API calls
│   ├── validator.py       ← Field validation (dates, amounts)
│   ├── output_writer.py   ← JSON output writer
│   └── logger.py          ← Centralized logging
├── main.py                ← Entry point (CLI)
├── requirements.txt
├── .env.example
└── README.md

---

## Setup & Run Locally

### 1. Clone the repo
```bash
git clone https://github.com/your-username/ai-doc-processor.git
cd ai-doc-processor
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure environment
```bash
cp .env.example .env
```
Open `.env` and add your Groq API key:
Get a free key at https://console.groq.com

### 4. Add documents
Place your `.pdf` or `.txt` files inside the `docs/` folder.
Sample documents are available in `sample_docs/` to test immediately.

### 5. Run the pipeline
```bash
python main.py
```

With custom paths:
```bash
python main.py --input ./docs --output ./output/results.json
```

---

## Sample Output
```json
[
  {
    "file": "invoice_jan.txt",
    "doc_type": "invoice",
    "extracted_fields": {
      "vendor_name": "Acme Ltd",
      "invoice_date": "2024-01-10",
      "due_date": "2024-01-31",
      "total_amount": 4956.00,
      "line_items": [
        "Web Development Services - 3000.00",
        "UI/UX Design - 800.00",
        "Hosting Setup - 400.00"
      ]
    },
    "summary": "Invoice from Acme Ltd dated January 10, 2024 for web development, UI/UX design, and hosting services totaling 4956.00 INR including 18% GST. Payment is due by January 31, 2024 via bank transfer to HDFC Bank.",
    "confidence": "high",
    "errors": [],
    "status": "processed"
  }
]
```

---

## Error Handling

| Scenario                  | Behaviour                                      |
|---------------------------|------------------------------------------------|
| Unsupported file type     | Logged and skipped, pipeline continues         |
| Empty or corrupt file     | Logged as skipped with reason                  |
| Scanned PDF (no text)     | Per-page warning, file marked as skipped       |
| LLM returns malformed JSON| Retried once with stricter prompt              |
| All retries exhausted     | Marked as `low_confidence`, logged for review  |

---

## Tradeoffs

- **Groq (Llama 3.3 70B) over OpenAI/Claude** — Free tier with no billing setup required, sufficient accuracy for structured extraction tasks.
- **Single JSON output over Google Sheets** — Simpler, no OAuth setup, easier to reproduce locally.
- **pdfplumber over PyMuPDF** — Cleaner API for text extraction; scanned PDFs are logged as warnings rather than crashing.
- **Sequential processing over async** — Kept simple for clarity; async batch processing is straightforward to add as a next step.

---

## Final Pipeline Summary
Processed : 3
Skipped   : 0
Failed    : 0
Total     : 3