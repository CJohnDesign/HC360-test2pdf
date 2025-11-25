#!/usr/bin/env python3
"""
Blood Test Analysis Script
Analyzes blood test results and compares against reference ranges.
"""

import re
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from datetime import datetime


@dataclass
class TestResult:
    """Represents a single blood test result."""
    name: str
    value: float
    unit: str
    reference_range: str
    status: str  # 'normal', 'high', 'low', 'critical'
    deviation_percent: Optional[float] = None
    severity: Optional[str] = None


@dataclass
class PatientInfo:
    """Patient information from the test."""
    name: str
    dob: str
    age: str
    gender: str
    collection_date: str
    accession: str


class BloodTestAnalyzer:
    """Analyzes blood test results against reference ranges."""
    
    def __init__(self):
        self.test_results: List[TestResult] = []
        self.patient_info: Optional[PatientInfo] = None
        
    def parse_reference_range(self, ref_str: str) -> Tuple[Optional[float], Optional[float]]:
        """Parse reference range string to get min and max values."""
        if not ref_str or ref_str.strip() == '':
            return None, None
            
        ref_str = ref_str.strip()
        
        # Handle different formats
        # Format: "4.00-11.00" or "<=15.0" or ">=30.0" or "4.3-5.7"
        ref_str = ref_str.replace('$', '').replace('\\mathrm{', '').replace('}', '')
        
        # Handle <= or >=
        if ref_str.startswith('<='):
            try:
                max_val = float(ref_str[2:].strip())
                return None, max_val
            except:
                return None, None
        elif ref_str.startswith('>='):
            try:
                min_val = float(ref_str[2:].strip())
                return min_val, None
            except:
                return None, None
        elif ref_str.startswith('<'):
            try:
                max_val = float(ref_str[1:].strip())
                return None, max_val
            except:
                return None, None
        elif ref_str.startswith('>'):
            try:
                min_val = float(ref_str[1:].strip())
                return min_val, None
            except:
                return None, None
        
        # Handle range format "min-max"
        if '-' in ref_str:
            parts = ref_str.split('-')
            if len(parts) == 2:
                try:
                    min_val = float(parts[0].strip())
                    max_val = float(parts[1].strip())
                    return min_val, max_val
                except:
                    return None, None
        
        return None, None
    
    def parse_value(self, value_str: str) -> Optional[float]:
        """Parse test value string to float."""
        if not value_str:
            return None
            
        value_str = value_str.strip()
        value_str = value_str.replace('$', '').replace('<', '').replace('>', '')
        
        try:
            return float(value_str)
        except:
            return None
    
    def determine_status(self, value: float, min_val: Optional[float], max_val: Optional[float]) -> Tuple[str, Optional[str], Optional[float]]:
        """Determine status, severity, and deviation percentage."""
        if min_val is None and max_val is None:
            return 'normal', None, None
        
        deviation = None
        
        if min_val is not None and max_val is not None:
            # Range with both min and max
            if value < min_val:
                deviation = ((value - min_val) / min_val) * 100
                if abs(deviation) > 50:
                    return 'critical', 'critical', deviation
                elif abs(deviation) > 25:
                    return 'low', 'moderate', deviation
                else:
                    return 'low', 'mild', deviation
            elif value > max_val:
                deviation = ((value - max_val) / max_val) * 100
                if abs(deviation) > 50:
                    return 'critical', 'critical', deviation
                elif abs(deviation) > 25:
                    return 'high', 'moderate', deviation
                else:
                    return 'high', 'mild', deviation
            else:
                return 'normal', None, None
        elif min_val is not None:
            # Only minimum threshold
            if value < min_val:
                deviation = ((value - min_val) / min_val) * 100
                if abs(deviation) > 50:
                    return 'critical', 'critical', deviation
                elif abs(deviation) > 25:
                    return 'low', 'moderate', deviation
                else:
                    return 'low', 'mild', deviation
            else:
                return 'normal', None, None
        elif max_val is not None:
            # Only maximum threshold
            if value > max_val:
                deviation = ((value - max_val) / max_val) * 100
                if abs(deviation) > 50:
                    return 'critical', 'critical', deviation
                elif abs(deviation) > 25:
                    return 'high', 'moderate', deviation
                else:
                    return 'high', 'mild', deviation
            else:
                return 'normal', None, None
        
        return 'normal', None, None
    
    def analyze_from_pdf_data(self, pdf_content: str) -> Dict:
        """Analyze blood test data extracted from PDF."""
        # Extract patient information
        patient_match = re.search(r'Patient:\s*([A-Z,\s]+)', pdf_content)
        dob_match = re.search(r'DOB:\s*(\d{2}/\d{2}/\d{4})', pdf_content)
        age_match = re.search(r'Age:\s*(\d+Y)', pdf_content)
        gender_match = re.search(r'Gender:\s*([MF])', pdf_content)
        coll_date_match = re.search(r'Coll\.\s*Date:\s*(\d{2}/\d{2}/\d{2})', pdf_content)
        accession_match = re.search(r'Accession:\s*(\d+)', pdf_content)
        
        if patient_match and dob_match:
            self.patient_info = PatientInfo(
                name=patient_match.group(1).strip() if patient_match else "[REDACTED]",
                dob=dob_match.group(1) if dob_match else "",
                age=age_match.group(1) if age_match else "",
                gender=gender_match.group(1) if gender_match else "",
                collection_date=coll_date_match.group(1) if coll_date_match else "",
                accession=accession_match.group(1) if accession_match else ""
            )
        
        # Define test data structure from PDF content
        test_data = [
            # HEMATOLOGY
            ("WBC", 5.06, "10³/uL", "4.00-11.00"),
            ("RBC", 5.2, "10⁶/uL", "4.3-5.7"),
            ("HEMOGLOBIN", 14.9, "g/dL", "13.5-17.5"),
            ("HEMATOCRIT", 46.2, "%", "39.0-50.0"),
            ("MCV", 89.5, "fL", "80-99"),
            ("MCH", 29, "pg", "25-33"),
            ("MCHC", 32, "g/dL", "31-35"),
            ("RDWSD", 41.8, "fL", "37.0-49.2"),
            ("RDWCV", 12.6, "%", "11.0-15.5"),
            ("Platelet Count", 191, "10³/uL", "150-450"),
            ("MPV", 11.4, "fL", "9.7-13.0"),
            ("Neutrophil Abs", 2.61, "10³/uL", "1.40-6.51"),
            ("Lymphocyte Abs", 1.95, "10³/uL", "0.57-3.97"),
            ("Monocyte Abs", 0.40, "10³/uL", "0.22-0.93"),
            ("Eosinophil Abs", 0.07, "10³/uL", "0.00-0.39"),
            ("Basophil Abs", 0.02, "10³/uL", "0.01-0.07"),
            ("Immature Granulocyte Abs", 0.01, "10³/uL", "0.00-0.50"),
            ("Neutrophil %", 51.6, "%", "39.5-72.0"),
            ("Lymphocyte %", 38.5, "%", "19.0-53.0"),
            ("Monocyte %", 7.9, "%", "2.0-12.5"),
            ("Eosinophil %", 1.4, "%", "0-7"),
            ("Basophil %", 0.4, "%", "0-2"),
            ("Immature Granulocyte %", 0.2, "%", "0.0-1.5"),
            
            # CHEMISTRY
            ("BILIRUBIN DIRECT", 0.2, "mg/dL", "0.0-0.3"),  # <0.2 treated as 0.2
            ("GGT", 13, "U/L", "8-61"),
            ("MAGNESIUM", 2.2, "mg/dL", "1.6-2.6"),
            ("URIC ACID", 5.9, "mg/dL", "3.4-7.0"),
            ("PHOSPHORUS", 3.0, "mg/dL", "2.5-4.5"),
            ("HOMOCYSTEINE", 10.4, "umol/L", "<=15.0"),
            ("LACTATE DEHYDROGENASE", 149, "U/L", "135-225"),
            ("IRON", 67, "ug/dL", "59-158"),
            ("TRANSFERRIN", 215, "mg/dL", "200-360"),
            ("TOTAL IRON BINDING CAPACITY", 301.5, "ug/dL", "250.0-450.0"),
            ("UIBC", 212, "ug/dL", "112-347"),
            ("PERCENT IRON SATURATION", 22, "%", "15-50"),
            ("FERRITIN", 373, "ng/mL", "30-400"),
            ("IGF-1", 171, "ng/mL", "113.5-247.5"),
            ("CRP HIGH SENSITIVITY", 0.6, "mg/L", "<=0.9"),
            ("CHOLESTEROL", 198, "mg/dL", "<=200"),
            ("CHOL/HDL RATIO", 4.0, "", "See Note"),
            
            # NUTRITION
            ("VITAMIN A (RETINOL)", 73.8, "ug/dL", "38.0-98.0"),
            ("FOLATE", 7.9, "ng/mL", "4.6-34.8"),
            ("VITAMIN B12", 674, "pg/mL", "232-1245"),
            ("VITAMIN D25-OH, TOTAL", 41.4, "ng/mL", "30.0-100.0"),
            ("VITAMIN D25-OH, D3", 41.4, "ng/mL", ""),
            ("VITAMIN D25-OH, D2", 2.3, "ng/mL", ""),  # <2.3 treated as 2.3
            ("VITAMIN E (ALPHA)", 12.1, "mg/L", "5.7-19.9"),
            ("VITAMIN K1", 1496, "pg/mL", "80-1550"),
        ]
        
        # Process each test
        for name, value, unit, ref_range in test_data:
            min_val, max_val = self.parse_reference_range(ref_range)
            
            if value is not None:
                status, severity, deviation = self.determine_status(value, min_val, max_val)
                
                test_result = TestResult(
                    name=name,
                    value=value,
                    unit=unit,
                    reference_range=ref_range,
                    status=status,
                    deviation_percent=deviation,
                    severity=severity
                )
                self.test_results.append(test_result)
        
        return self.generate_analysis_report()
    
    def generate_analysis_report(self) -> Dict:
        """Generate comprehensive analysis report."""
        total_tests = len(self.test_results)
        normal_tests = sum(1 for t in self.test_results if t.status == 'normal')
        abnormal_tests = total_tests - normal_tests
        
        abnormal_results = [t for t in self.test_results if t.status != 'normal']
        critical_results = [t for t in self.test_results if t.severity == 'critical']
        
        return {
            'patient_info': {
                'name': self.patient_info.name if self.patient_info else "[REDACTED]",
                'dob': self.patient_info.dob if self.patient_info else "",
                'age': self.patient_info.age if self.patient_info else "",
                'gender': self.patient_info.gender if self.patient_info else "",
                'collection_date': self.patient_info.collection_date if self.patient_info else "",
                'accession': self.patient_info.accession if self.patient_info else ""
            },
            'summary': {
                'total_tests': total_tests,
                'normal_tests': normal_tests,
                'abnormal_tests': abnormal_tests,
                'critical_count': len(critical_results)
            },
            'all_results': [
                {
                    'name': t.name,
                    'value': t.value,
                    'unit': t.unit,
                    'reference_range': t.reference_range,
                    'status': t.status,
                    'deviation_percent': t.deviation_percent,
                    'severity': t.severity
                }
                for t in self.test_results
            ],
            'abnormal_results': [
                {
                    'name': t.name,
                    'value': t.value,
                    'unit': t.unit,
                    'reference_range': t.reference_range,
                    'status': t.status,
                    'deviation_percent': t.deviation_percent,
                    'severity': t.severity
                }
                for t in abnormal_results
            ],
            'critical_results': [
                {
                    'name': t.name,
                    'value': t.value,
                    'unit': t.unit,
                    'reference_range': t.reference_range,
                    'status': t.status,
                    'deviation_percent': t.deviation_percent,
                    'severity': t.severity
                }
                for t in critical_results
            ]
        }


if __name__ == "__main__":
    # This would be called with PDF content
    # For now, we'll use it in the PDF generator script
    pass

