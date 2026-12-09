import json
import re


def chunk_text(text, chunk_size=30):
    """
    Splits the given text into chunks of size 'chunk_size', preserving sentence boundaries.
    Returns a list of chunk strings.
    """
    # TODO: Split text into sentences using regex
    # Hint: Use re.split() with appropriate punctuation marks
    sentences = re.split('[.?!]+', text)

    # TODO: Process sentences into chunks while respecting chunk_size
    # Hint: Keep track of word count and create new chunks when needed
    chunks = []
    chunk_in_progress = False
    chunk_words = []
    chunk_word_count = 0
    for i, sentence in enumerate(sentences):
        if sentence:  # Only consider non-empty sentences in order to create only non-empty chunks
            words = sentence.split()
            if chunk_word_count + len(words) >= chunk_size and not chunk_in_progress:  # keep sentence intact as its own chunk
                chunk_words += words
                chunk_word_count += len(words)
                chunks.append(" ".join(chunk_words))
                chunk_in_progress = False
                chunk_words = []
                chunk_word_count = 0
            elif chunk_word_count + len(words) < chunk_size and not chunk_in_progress:
                chunk_words += words
                chunk_word_count += len(words)
                chunk_in_progress = True
            elif chunk_word_count + len(words) < chunk_size and chunk_in_progress:
                chunk_words += words
                chunk_word_count += len(words)
                chunk_in_progress = True
            elif chunk_word_count + len(words) == chunk_size and chunk_in_progress:
                chunk_words += words
                chunk_word_count += len(words)
                chunks.append(" ".join(chunk_words))
                chunk_in_progress = False
                chunk_words = []
                chunk_word_count = 0
            elif chunk_word_count + len(words) > chunk_size and chunk_in_progress:
                chunks.append(" ".join(chunk_words))
                chunk_in_progress = False
                chunk_words = []
                chunk_word_count = 0
                chunk_words += words
                chunk_word_count += len(words)
                chunk_in_progress = True

    if len(chunk_words):
        chunks.append(" ".join(chunk_words))

    return chunks


def load_and_chunk_corpus(file_path, chunk_size=50):
    """
    Loads a dataset from JSON 'file_path', then splits each document into smaller chunks.
    Metadata such as 'doc_id' and 'category' is included with each chunk.
    """
    with open(file_path, "r") as file:
        data = json.load(file)
    
    all_chunks = []
    for doc in data:
        doc_id = doc["id"]
        doc_text = doc["content"]
        doc_category = doc.get("category", "general")
        doc_chunks = chunk_text(doc_text, chunk_size)
        
        for chunk_id, chunk_str in enumerate(doc_chunks):
            all_chunks.append({
                "doc_id": doc_id,
                "chunk_id": chunk_id,
                "category": doc_category,
                "text": chunk_str
            })
    
    return all_chunks