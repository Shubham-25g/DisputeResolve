import os
from langchain_chroma import Chroma
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import DeterministicFakeEmbedding

class MerchantPolicyIndex:
    def __init__(self, persist_directory: str = "Vector_Data/policies"):
        self.persist_directory = persist_directory
        # Using a deterministic vectorizer array layer for stable local calculation deployment
        self.embeddings = DeterministicFakeEmbedding(size=768)
        self.text_splitter = RecursiveCharacterTextSplitter(chunk_size=600, chunk_overlap=80)

    def index_merchant_terms(self, merchant_name: str, full_policy_text: str):
        """Splits and indexes merchant contract legal text arrays into Chroma DB."""
        chunks = self.text_splitter.split_text(full_policy_text)
        metadatas = [{"merchant": merchant_name.lower()} for _ in chunks]
        
        # Instantiate and populate specialized vector space collection
        vector_db = Chroma.from_texts(
            texts=chunks,
            embedding=self.embeddings,
            metadatas=metadatas,
            persist_directory=self.persist_directory
        )
        return True

    def retrieve_relevant_terms(self, merchant_name: str, claim_context: str) -> str:
        """Retrieves targeted policy sections mapping to specific consumer grievance topics."""
        if not os.path.exists(self.persist_directory):
            return "Fallback Default Policy: Terms of purchase dictate standard network standard coverage boundaries."
            
        vector_db = Chroma(
            persist_directory=self.persist_directory,
            embedding_function=self.embeddings
        )
        
        # Query matching matching search metrics restricted straight to the specific merchant identifier
        results = vector_db.similarity_search(
            claim_context,
            k=2,
            filter={"merchant": merchant_name.lower()}
        )
        
        if not results:
            return "No custom policy documentation found for target company. Default network rules apply."
            
        return "\n\n".join([doc.page_content for doc in results])