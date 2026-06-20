import os
from langchain_community.document_loaders import DirectoryLoader, UnstructuredMarkdownLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma

# 1. Define paths
DOCS_DIR = "/root/drogonmd_files/"
DB_DIR = "/root/chroma_db/"

print(f"Loading markdown files from {DOCS_DIR}...")

# 2. Load the Markdown files
loader = DirectoryLoader(DOCS_DIR, glob="**/*.md", loader_cls=UnstructuredMarkdownLoader)
documents = loader.load()
print(f"Loaded {len(documents)} documents.")

# 3. Chop the text into chunks the AI can easily digest
text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
chunks = text_splitter.split_documents(documents)
print(f"Split into {len(chunks)} chunks.")

# 4. Initialize the local embedding model (runs completely offline)
print("Downloading embedding model (this might take a minute)...")
embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

# 5. Create and save the Vector Database
print("Building ChromaDB vector store...")
vector_store = Chroma.from_documents(
    documents=chunks, 
    embedding=embeddings, 
    persist_directory=DB_DIR
)

print(f"Success! Database saved to {DB_DIR}")
