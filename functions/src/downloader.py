import requests
import io
import os

def download_file(filepath):
  headers = {'User-Agent': 'Mozilla/5.0'}
  response = requests.get(filepath, headers=headers)
  response.raise_for_status()
  pdf_obj = io.BytesIO(response.content)
  pdf_obj.seek(0)
  filename = filepath.split('/')[-1].split("?")[0]
  local_filepath = os.path.join('/tmp', filename)

  with open(local_filepath, 'wb') as f:
    f.write(pdf_obj.getbuffer())
  
  return local_filepath

