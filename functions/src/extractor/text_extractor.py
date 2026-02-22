import pdfplumber

def extract_text(filepath):
  pages = []
  
  with pdfplumber.open(filepath) as pdf:
    for page in pdf.pages[:10]:
      pages.append(page.extract_text())

  return pages