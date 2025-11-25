# Analyze Command

## Purpose
Analyze blood test results to identify abnormalities, compare values against normal ranges, and provide medical insights.

## Instructions for Cursor Agent

When executing the analyze command on blood test data:

1. **Data Processing**
   - Parse the blood test data structure
   - Extract test names, values, units, and reference ranges
   - Identify the date of the test

2. **Value Comparison**
   - Compare each test value against its normal/reference range
   - Flag values that are:
     - Above normal (high)
     - Below normal (low)
     - Within normal range
   - Note critical values that require immediate attention

3. **Analysis Components**
   - **Normal Range Comparison**: Compare each value to standard reference ranges
   - **Abnormality Detection**: Identify and flag abnormal values
   - **Trend Analysis**: If multiple tests exist, identify trends over time
   - **Critical Alerts**: Highlight values that are critically high or low

4. **Output Format**
   - Summary of total tests analyzed
   - Count of normal vs abnormal values
   - Detailed breakdown of each abnormal value:
     - Test name
     - Actual value
     - Normal range
     - Deviation percentage
     - Severity level (mild, moderate, severe, critical)
   - Recommendations or notes (if applicable)

## Example Usage
```
@analyze [blood test file or data]
```

## Notes
- Use standard medical reference ranges for blood tests
- Provide clear, actionable insights
- Flag critical values prominently
- Maintain medical accuracy in analysis

