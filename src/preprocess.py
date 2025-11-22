import glob, os , hashlib , re, json

DOC_DIR = "../data/docs"

MANIFEST_FILE = "../cache/manifest.json"

def clean_text(text):

    text = text.lower()
    text = re.sub(r'<[^>]+>', ' ', text)  # Remove HTML tags
    text = re.sub(r'\s+',' ',text).strip()
    return text

def sha256_of_text(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()

def build_manifest():
    manifest = []

    for p in sorted(glob.glob(os.path.join(DOC_DIR, "*.txt"))):
        with open(p,"r",encoding="utf-8",errors="ignore") as f:
            raw = f.read()

            cleaned = clean_text(raw)
            h = sha256_of_text(cleaned)
            doc_id = os.path.splitext(os.path.basename(p))[0]

            manifest.append({
                "doc_id": doc_id,
                "path": p,
                "length": len(cleaned.split()),
                "hash": h,
                "preview": cleaned[:400]
            })
    os.makedirs(os.path.dirname(MANIFEST_FILE),exist_ok=True)

    with open(MANIFEST_FILE,"w",encoding="utf-8") as f:
        json.dump(manifest,f,indent=2)

    print(f"Manifest created with {len(manifest)} documents at: {MANIFEST_FILE}")

if __name__ == "__main__":
    build_manifest()




