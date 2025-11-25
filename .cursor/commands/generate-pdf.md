# Generate PDF Command

## Purpose
Generate a professionally formatted PDF report from blood test data, including formatted tables, visualizations, and analysis summaries.

## Instructions for Cursor Agent

When executing the generate-pdf command on blood test data:

1. **Data Preparation**
   - Ensure blood test data is properly formatted
   - Include all test results, values, units, and reference ranges
   - Include analysis results if available
   - Include patient information (if not redacted) or placeholder text

2. **PDF Structure**
   - **Header Section**
     - Report title: "Blood Test Report"
     - Date of test
     - Patient identifier (or [REDACTED] if redacted)
   
   - **Results Table**
     - Formatted table with columns:
       - Test Name
       - Result Value
       - Units
       - Reference Range
       - Status (Normal/Abnormal/High/Low)
     - Color coding for abnormal values (if possible)
   
   - **Visualizations** (if applicable)
     - Charts showing values vs. reference ranges
     - Trend graphs if multiple tests available
     - Bar charts or line graphs for key metrics
   
   - **Analysis Summary**
     - Summary of findings
     - List of abnormal values
     - Critical alerts
     - Recommendations (if provided)
   
   - **Footer**
     - Report generation date
     - Disclaimer text

3. **Formatting Requirements**
   - Professional medical report layout
   - Clear typography and spacing
   - Consistent formatting throughout
   - Page breaks where appropriate
   - Proper margins and alignment

4. **Output**
   - Generate PDF file with descriptive filename
   - Include timestamp in filename (e.g., `blood_test_report_YYYYMMDD.pdf`)
   - Save to appropriate location
   - Provide file path and confirmation

## Example Usage
```
@generate-pdf [blood test file or data]
```

## Notes
- Ensure PDF is readable and professional
- Maintain medical accuracy
- Include all relevant information
- Follow HIPAA compliance if patient data is included
- Use appropriate PDF generation library (e.g., pdfkit, jsPDF, or similar)

