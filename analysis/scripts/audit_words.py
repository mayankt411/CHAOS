import docx

def audit_word_count(docx_path):
    doc = docx.Document(docx_path)
    start_idx, end_idx = None, None
    for i, p in enumerate(doc.paragraphs):
        t = p.text.strip()
        if t == "1. Introduction and Significance of the Study":
            start_idx = i
        elif t == "5. References":
            end_idx = i
            break
            
    paras = []
    for p in doc.paragraphs[start_idx:end_idx]:
        t = p.text.strip()
        if not t: 
            continue
        if t.startswith(('Figure', 'Table')): 
            continue
        if any(t.startswith(f"{i}.") for i in range(1, 6)): 
            continue
        paras.append(t)
        
    total_body = sum(len(x.split()) for x in paras)
    return total_body

if __name__ == "__main__":
    path = r"C:\Users\Mayan\.gemini\antigravity\scratch\Fault_Awareness_Simulator\ECTE498_Thesis_Proposal_Submission_2_Revised.docx"
    print("Strict Body Paragraph Word Count:", audit_word_count(path))
