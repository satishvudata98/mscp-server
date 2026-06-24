import os
from dotenv import load_dotenv
from langchain_openai import AzureOpenAIEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_core.documents import Document

load_dotenv(override=False)

DOCS = [
    Document(page_content="Sharp 4K TV model LC-55P8000U: No picture fix — check HDMI cable, reset settings via Menu > Setup > Reset.", metadata={"product": "TV"}),
    Document(page_content="Sharp AC model AH-XP13SHV: Not cooling — clean air filter monthly, check if temperature set below room temp.", metadata={"product": "AC"}),
    Document(page_content="Sharp Refrigerator SJ-EX455P: Not cooling — ensure door seal is intact, set thermostat to 3-4, clean condenser coils.", metadata={"product": "Refrigerator"}),
    Document(page_content="Sharp Microwave R-898C: Not heating — check door latch, avoid metal containers, run self-test via Settings > Diagnostics.", metadata={"product": "Microwave"}),
    Document(page_content="All Sharp products carry a 1-year standard warranty from purchase date. ACs carry 5-year compressor warranty.", metadata={"type": "warranty"}),
    Document(page_content="Installation service available for AC and large appliances. Call 1800-102-1955 or book online at sharp-india.com/service.", metadata={"type": "installation"}),
    Document(page_content="Spare parts available: TV remote (part# RC-T01), AC filter (part# FLT-XP13), fridge door seal (part# DS-EX455).", metadata={"type": "parts"}),
]

def create_embeddings(persist_directory: str = "./chroma_db", collection_name: str = "sharp_kb") -> int:
    embeddings = AzureOpenAIEmbeddings(
        azure_endpoint=os.environ["AZURE_OPENAI_ENDPOINT"],
        azure_deployment="text-embedding-3-small",
        openai_api_version=os.environ["OPENAI_API_VERSION"],
        api_key=os.environ["AZURE_OPENAI_API_KEY"],
    )

    vectorstore = Chroma.from_documents(
        DOCS,
        embeddings,
        collection_name=collection_name,
        persist_directory=persist_directory,
    )
    created = vectorstore._collection.count()
    print(f"Embeddings created and persisted to {persist_directory} (docs={created})")
    return created


if __name__ == "__main__":
    create_embeddings()
