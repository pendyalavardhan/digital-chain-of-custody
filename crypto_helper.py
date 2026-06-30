import hashlib

def generate_file_hash(file_path):
    """
    Generates a unique SHA-256 cryptographic hash for a given file.
    If even a single letter inside the file changes, this hash changes completely.
    """
    sha256_hash = hashlib.sha256()
    
    # Open the file in 'rb' mode (Read Binary) so it works for text, images, or PDFs
    with open(file_path, "rb") as f:
        # Read the file in small 4096-byte blocks so the computer doesn't run out of memory
        for byte_block in iter(lambda: f.read(4096), b""):
            sha256_hash.update(byte_block)
            
    # Return the final 64-character hexadecimal string
    return sha256_hash.hexdigest()