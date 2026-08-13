import argparse
import os
import re
from docx import Document
from presidio_analyzer import AnalyzerEngine, PatternRecognizer, Pattern
from presidio_analyzer.nlp_engine import NlpEngineProvider
from faker import Faker

def get_fake_value(entity_type, original_text, mapping, fake):
    if original_text in mapping:
        return mapping[original_text]
    
    if entity_type == 'PERSON':
        fake_val = fake.name()
    elif entity_type == 'EMAIL_ADDRESS':
        fake_val = fake.email()
    elif entity_type == 'PHONE_NUMBER':
        fake_val = fake.phone_number()
    elif entity_type == 'ORGANIZATION':
        fake_val = fake.company()
    elif entity_type in ['LOCATION', 'GPE']:
        fake_val = fake.address().replace('\n', ', ')
    elif entity_type in ['US_SSN', 'GENERIC_SSN']:
        fake_val = fake.ssn()
    elif entity_type in ['CREDIT_CARD', 'GENERIC_CC']:
        fake_val = fake.credit_card_number()
    elif entity_type in ['DATE_TIME', 'DOB']:
        fake_val = fake.date()
    elif entity_type == 'IP_ADDRESS':
        fake_val = fake.ipv4()
    else:
        fake_val = f"<{entity_type}>"
        
    mapping[original_text] = fake_val
    return fake_val

def get_analyzer():
    # Configure Presidio to use the small (12MB) spacy model instead of the 400MB one to speed up cloud deployment
    configuration = {
        "nlp_engine_name": "spacy",
        "models": [{"lang_code": "en", "model_name": "en_core_web_sm"}],
    }
    provider = NlpEngineProvider(nlp_configuration=configuration)
    nlp_engine = provider.create_engine()
    
    analyzer = AnalyzerEngine(nlp_engine=nlp_engine, supported_languages=["en"])
    
    # Custom recognizer for generic SSN (without checksum)
    ssn_pattern = Pattern(name="generic_ssn", regex=r"\b\d{3}-\d{2,3}-\d{4}\b", score=0.85)
    ssn_recognizer = PatternRecognizer(supported_entity="GENERIC_SSN", patterns=[ssn_pattern])
    analyzer.registry.add_recognizer(ssn_recognizer)
    
    # Custom recognizer for generic credit card (without checksum)
    cc_pattern = Pattern(name="generic_cc", regex=r"\b(?:\d[ -]*?){13,16}\b", score=0.85)
    cc_recognizer = PatternRecognizer(supported_entity="GENERIC_CC", patterns=[cc_pattern])
    analyzer.registry.add_recognizer(cc_recognizer)
    
    # Custom recognizer for Indian Phone Number
    phone_pattern = Pattern(name="indian_phone", regex=r"\+91[\s-]?\d{10}", score=0.85)
    phone_recognizer = PatternRecognizer(supported_entity="PHONE_NUMBER", patterns=[phone_pattern])
    analyzer.registry.add_recognizer(phone_recognizer)
    
    # Custom recognizer for DOB
    dob_pattern = Pattern(name="dob", regex=r"\b\d{4}-\d{2}-\d{2}\b", score=0.85)
    dob_recognizer = PatternRecognizer(supported_entity="DOB", patterns=[dob_pattern])
    analyzer.registry.add_recognizer(dob_recognizer)
    
    return analyzer

def redact_text(text, analyzer, mapping, fake):
    if not text or not text.strip():
        return text
    
    # We remove DATE_TIME from built-in to avoid detecting "9012" as a year, we use DOB instead
    # Wait, let's keep DATE_TIME but maybe lower priority, or just use it.
    entities = [
        "PERSON", "EMAIL_ADDRESS", "PHONE_NUMBER", "ORGANIZATION", 
        "LOCATION", "US_SSN", "GENERIC_SSN", "CREDIT_CARD", "GENERIC_CC", 
        "DATE_TIME", "DOB", "IP_ADDRESS"
    ]
    
    results = analyzer.analyze(text=text, entities=entities, language='en')
    
    if not results:
        return text

    # Filter out overlapping entities (keep highest score / longest match)
    # A simple way is to sort by start, then resolve overlaps
    filtered_results = []
    results = sorted(results, key=lambda x: (x.start, -x.score, -(x.end - x.start)))
    
    for res in results:
        # Check overlap
        overlap = False
        for f_res in filtered_results:
            if max(res.start, f_res.start) < min(res.end, f_res.end):
                overlap = True
                break
        if not overlap and res.score >= 0.5:
            filtered_results.append(res)

    # Sort results in reverse order so replacing doesn't shift the indices
    filtered_results = sorted(filtered_results, key=lambda x: x.start, reverse=True)
    
    redacted_text = text
    for result in filtered_results:
        start = result.start
        end = result.end
        entity_type = result.entity_type
        
        original_text = redacted_text[start:end]
        
        # Filter out common false positives for PERSON and ORGANIZATION (especially on CVs/Resumes)
        ignore_list = [
            'email', 'telephone', 'phone', 'contact', 'registrar', 'order', 'ticket',
            'software', 'engineering', 'machine learning', 'network', 'database', 'algorithm',
            'grade', 'school', 'certificate', 'skill', 'project', 'design', 'student', 'instructor',
            'tensorflow', 'pytorch', 'keras', 'react', 'node', 'express', 'docker', 'tableau',
            'power bi', 'numpy', 'pandas', 'coursera', 'ibm', 'nptel', 'leetcode', 'codeforces',
            'c++', 'java', 'javascript', 'python', 'flask', 'system', 'target', 'complete',
            'bachelor', 'technology', 'university', 'college', 'ui', 'socket.io', 'dp', 'cs'
        ]
        
        lower_text = original_text.lower().strip(': -/')
        if (entity_type in ['PERSON', 'ORGANIZATION']) and (
            lower_text in ignore_list or 
            any(w in lower_text for w in ['engineering', 'technology', 'science', 'project', 'title', 'skills'])
        ):
            continue
            
        # Ignore random 4 digit numbers being caught as DATE_TIME
        if entity_type == 'DATE_TIME' and re.match(r'^\d{4}$', original_text.strip()):
            continue
            
        fake_val = get_fake_value(entity_type, original_text, mapping, fake)
        redacted_text = redacted_text[:start] + str(fake_val) + redacted_text[end:]
            
    return redacted_text

def process_docx(input_path, output_path):
    print(f"Reading {input_path}...")
    doc = Document(input_path)
    
    analyzer = get_analyzer()
    fake = Faker()
    # Ensure consistent mapping across the entire document
    mapping = {}
    
    print("Redacting paragraphs...")
    for para in doc.paragraphs:
        para.text = redact_text(para.text, analyzer, mapping, fake)
        
    print("Redacting tables...")
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                for para in cell.paragraphs:
                    para.text = redact_text(para.text, analyzer, mapping, fake)
                    
    print(f"Saving redacted document to {output_path}...")
    doc.save(output_path)
    print("Done!")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Redact PII from a Word document (.docx).")
    parser.add_argument("input", help="Path to input .docx file")
    parser.add_argument("output", help="Path to output .docx file")
    
    args = parser.parse_args()
    
    if not os.path.exists(args.input):
        print(f"Error: Input file '{args.input}' not found.")
    else:
        process_docx(args.input, args.output)
