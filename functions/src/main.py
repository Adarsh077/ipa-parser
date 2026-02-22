import json
from .downloader import download_file
from .extractor.text_extractor import extract_text
from .detector import detect

def handler(event, context):
    try:
        if not event['body']:
            return {
                "statusCode": 400,
                "message": "body is required"
            }
            
        body = json.loads(event['body'])

        if not body or not body['filepath']:
            return {
                "statusCode": 400,
                "message": "filepath is required"
            }

        fileurl = body['filepath']

        filepath = download_file(fileurl)
        pages = extract_text(filepath)
        data = detect(pages)
        
        return {
            "statusCode": 200,
            "body": data,
        }
    except Exception as e:
        print(e)
        return {
            "statusCode": 500,
            "error": e,
        }
