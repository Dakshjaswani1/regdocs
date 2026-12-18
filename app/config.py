"""All settings come from environment variables (loaded from .env locally)"""

import os

from dotenv import load_dotenv

load_dotenv()

#LLM via huggingface inference providers

HF_TOKEN=os.environ["HF_TOKEN"] #crash early if missing
LLM_MODEL=os.getenv("LLM_MODEL","meta-llama/Llama-3.1-8B-Instruct")
LLM_MAX_TOKENS=int(os.getenv("LLM_MAX_TOKENS","800"))


# embeddings run locally with sentence transformers

EMBED_MODEL=os.getenv("EMBED_MODEL","BAAI/bge-small-en-v1.5")

#vector store: Qdrant in local file mode(no server yet)

QDRANT_PATH=os.getenv("QDRANT_PATH","./qdrant_data")
COLLECTION=os.getenv("COLLECTION","regdocs")


#parsing, chunking, retrieval

CHUNK_SIZE=int(os.getenv("CHUNK_SIZE","1200"))
CHUNK_OVERLAP=int(os.getenv("CHUNK_OVERLAP","200"))
TOP_K=int(os.getenv("TOP_K","5"))
MIN_CHARS_PER_PAGE=int(os.getenv("MIN_CHARS_PER_PAGE","400"))