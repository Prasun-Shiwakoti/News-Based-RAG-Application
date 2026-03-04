import hashlib

def hash_text(text, length=16):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()[:length]

def check_embedding_exist(collection, id_text):
    try:
        collection_with_url = collection.get(ids=[hash_text(id_text)])['ids']
        return True if collection_with_url else False
    except Exception:
        return False