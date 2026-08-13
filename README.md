# PII Redaction Tool

This project provides a robust, extensible Python script to detect and redact Personally Identifiable Information (PII) from Word documents (.docx).

## Approach

The solution uses **Microsoft Presidio** for PII detection, which internally utilizes **spaCy's** Named Entity Recognition (NER) models alongside pattern-matching recognizers. **Faker** is used to generate realistic, structurally valid fake replacements instead of static placeholders like `<PERSON>`, ensuring the redacted document maintains its original readability and context.

The script scans both paragraphs and tables within a DOCX file. It uses a consistent mapping dictionary to ensure that the same original PII (e.g., a specific name or email) is replaced by the same fake alternative throughout the document.

### Supported Entities
The script targets the following PII types:
- **Full names** (`PERSON`)
- **Email addresses** (`EMAIL_ADDRESS`)
- **Phone numbers** (`PHONE_NUMBER`)
- **Company names** (`ORGANIZATION`)
- **Physical/mailing addresses** (`LOCATION`, `GPE`)
- **Social Security Numbers (SSNs)** (`US_SSN` and a custom `GENERIC_SSN` recognizer)
- **Credit card numbers** (`CREDIT_CARD` and a custom `GENERIC_CC` recognizer)
- **Dates of birth** (`DATE_TIME` and a custom `DOB` recognizer)
- **IP addresses** (`IP_ADDRESS`)

## Custom Recognizers
To ensure high recall on the provided data, custom `PatternRecognizer` instances were added to the Presidio `AnalyzerEngine`:
- **Generic SSNs & Credit Cards**: Presidio's default behavior strictly enforces checksum validation for SSNs and credit cards. Since "dummy" data often fails these checks, custom regex-based recognizers were added to confidently catch format-matching patterns.
- **Indian Phone Numbers & DOBs**: Added robust regex fallbacks to ensure formatting idiosyncrasies are caught.

## False Positives and Negatives (Tradeoffs)
- **False Negatives (Recall Issues)**: The spaCy `en_core_web_lg` model is heavily biased toward Western names due to its training corpus. As a result, it fails to recognize some Indian names (e.g., *Kushal Subbayya Hegde*, *Sarthak Malvadkar*). A tradeoff was made here to prioritize precision: rather than using an overly aggressive regex for capitalized words (which would erroneously redact terms like "Ticket Log" or "Red Herring"), the script relies on the NLP model. In a production environment, this is mitigated by fine-tuning the model or utilizing a HuggingFace Transformer model (e.g., `dslim/bert-base-NER`).
- **False Positives (Precision Issues)**: Contextual words such as "Email", "Telephone", or "Order" are sometimes falsely classified as `PERSON` by the NLP engine depending on punctuation and casing. To improve precision, an explicit filter was added to ignore these common context keys when tagged as `PERSON`, successfully preventing them from being redacted.

## Extensibility
To add a new PII type (e.g., IBAN or Passport Number):
1. Define a new `Pattern` with the appropriate regex.
2. Register it with the `AnalyzerEngine` using a `PatternRecognizer` in the `get_analyzer()` function.
3. Add a fallback logic block in `get_fake_value()` to map the new entity type to a relevant Faker generator.
