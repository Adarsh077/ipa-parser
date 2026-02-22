import requests
import io

def download_file(filepath):
  headers = {'User-Agent': 'Mozilla/5.0'}
  response = requests.get(filepath, headers=headers)
  response.raise_for_status()
  pdf_obj = io.BytesIO(response.content)
  pdf_obj.seek(0)
  filename = filepath.split('/')[-1].split("?")[0]

  with open(filename, 'wb') as f:
    f.write(pdf_obj.getbuffer())
  
  return filename

