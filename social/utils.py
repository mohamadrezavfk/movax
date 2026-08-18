import re

def extract_hashtags(content):
    return re.findall(r'#(\w+)',content,re.UNICODE)