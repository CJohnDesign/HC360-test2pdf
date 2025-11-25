# Redact Command

## Purpose
Remove sensitive patient information from blood test data to protect patient privacy and comply with HIPAA regulations.

## Instructions for Cursor Agent

When executing the redact command on blood test data:

1. **Identify Sensitive Information**
   - Patient names (first, last, full names)
   - Date of birth (DOB)
   - Patient ID numbers
   - Social Security Numbers (SSN)
   - Medical record numbers
   - Contact information (phone, email, address)
   - Insurance information
   - Any other personally identifiable information (PII)

2. **Redaction Process**
   - Replace identified sensitive information with placeholder text (e.g., `[REDACTED]` or `[PATIENT NAME]`)
   - Maintain the structure and format of the original data
   - Preserve all blood test values and medical data
   - Keep test names, dates (without patient DOB), and result values intact

3. **Output**
   - Provide the redacted version of the blood test data
   - Maintain the same file format as the input (JSON, CSV, etc.)
   - Include a summary of what was redacted

## Example Usage
```
@redact [blood test file or data]
```

## Notes
- Always preserve medical test results and values
- Only redact identifying patient information
- Maintain data integrity for analysis purposes

