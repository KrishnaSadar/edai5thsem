import os
import json
import pandas as pd
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.schema import Document
import shutil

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

    def ingest_file(self, file_path: str):
        """
        Ingests a file into the vector database.
        Supports CSV, JSON, and TXT.
        """
        docs = self._load_and_chunk(file_path)
        if docs:
            self.vector_store.add_documents(docs)
            self.vector_store.persist()
            print(f"Ingested {len(docs)} chunks from {file_path}")
        else:
            print(f"No content found in {file_path}")

    def get_retriever(self, k=5):
        """
        Returns a retriever object.
        """
        return self.vector_store.as_retriever(search_kwargs={"k": k})

    def _load_and_chunk(self, file_path: str):
        """
        Loads a file and splits it into chunks.
        """
        ext = os.path.splitext(file_path)[1].lower()
        docs = []

        try:
            if ext == ".csv":
                # Treat CSV as text to avoid too many embedding calls per row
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
                print(f"Unsupported file type: {ext}")
                return []

        except Exception as e:
            print(f"Error processing {file_path}: {e}")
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
                self.vector_store.persist()
                print("Database cleared.")
            else:
                print("Database already empty.")
        except Exception as e:
            print(f"Error clearing DB: {e}")
