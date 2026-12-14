import os
import json
import pandas as pd
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma
try:
    from langchain.text_splitter import RecursiveCharacterTextSplitter
except ImportError:
    from langchain_text_splitters import RecursiveCharacterTextSplitter
try:
    from langchain.schema import Document
except ImportError:
    from langchain_core.documents import Document
import shutil
import logging
import time

# Setup Logging (reuse same config if possible, or just get logger)
logger = logging.getLogger("uvicorn") # Use uvicorn logger or root

class RAGPipeline:
    def __init__(self, persist_directory="./chroma_db"):
        self.persist_directory = persist_directory
        # Use local embeddings (no API calls, no rate limits!)
        self.embeddings = HuggingFaceEmbeddings(
            model_name="all-MiniLM-L6-v2",
            model_kwargs={'device': 'cpu'}
        )
        self.vector_store = Chroma(
            persist_directory=self.persist_directory,
            embedding_function=self.embeddings
        )

    def ingest_file(self, file_path: str, batch_size=100):
        """
        Ingests a file into the vector database.
        Supports CSV, JSON, and TXT.
        Uses batching to handle large files efficiently.
        """
        start_time = time.time()
        logger.info(f"📥 Starting ingestion for {file_path}")
        
        docs = self._load_and_chunk(file_path)
        if docs:
            logger.info(f"Loaded {len(docs)} chunks from {file_path}")
            
            # Process in batches to avoid batch size errors
            total_batches = (len(docs) + batch_size - 1) // batch_size
            for i in range(0, len(docs), batch_size):
                batch = docs[i:i + batch_size]
                batch_num = i // batch_size + 1
                logger.info(f"Ingesting batch {batch_num}/{total_batches} ({len(batch)} chunks)...")
                self.vector_store.add_documents(batch)
            
            # self.vector_store.persist() # Chroma 0.4+ persists automatically or via specific calls, but safe to keep if older version
            logger.info(f"✅ Successfully ingested {len(docs)} chunks in {total_batches} batches. Time: {time.time() - start_time:.2f}s")
        else:
            logger.warning(f"⚠️ No content found in {file_path} or unsupported format.")

    def get_retriever(self, k=5, filter=None):
        """
        Returns a retriever object.
        """
        search_kwargs = {"k": k}
        if filter is not None:
            search_kwargs["filter"] = filter
        return self.vector_store.as_retriever(search_kwargs=search_kwargs)

    def _load_and_chunk(self, file_path: str):
        """
        Loads a file and splits it into chunks.
        """
        ext = os.path.splitext(file_path)[1].lower()
        docs = []

        try:
            if ext == ".csv":
                # Treat CSV as text to avoid too many embedding calls per row
                # Optimization: For very large CSVs, maybe don't read all at once if > 100MB. 
                # But for 6MB, reading all is fine.
                with open(file_path, "r", encoding="utf-8") as f:
                    content = f.read()
                splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)
                docs = splitter.create_documents([content], metadatas=[{"source": file_path}])
            
            elif ext == ".json":
                with open(file_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                
                # If list of objects, treat each as a doc
                if isinstance(data, list):
                    for item in data:
                        content = json.dumps(item)
                        docs.append(Document(page_content=content, metadata={"source": file_path}))
                else:
                    # If single object, dump string and chunk
                    content = json.dumps(data)
                    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)
                    docs = splitter.create_documents([content], metadatas=[{"source": file_path}])

            elif ext == ".txt":
                with open(file_path, "r", encoding="utf-8") as f:
                    content = f.read()
                splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)
                docs = splitter.create_documents([content], metadatas=[{"source": file_path}])
            
            else:
                logger.error(f"Unsupported file type: {ext}")
                return []

        except Exception as e:
            logger.error(f"Error processing {file_path}: {e}")
            return []

        return docs

    def clear_db(self):
        """
        Clears the vector database.
        """
        try:
            # Try to delete the collection content
            ids = self.vector_store.get()["ids"]
            if ids:
                self.vector_store.delete(ids)
                # self.vector_store.persist()
                logger.info("Database cleared.")
            else:
                logger.info("Database already empty.")
        except Exception as e:
            logger.error(f"Error clearing DB: {e}")
