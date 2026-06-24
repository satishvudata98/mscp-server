import os
from dotenv import load_dotenv
from fastmcp import FastMCP
from langchain_openai import AzureOpenAIEmbeddings
from langchain_community.vectorstores import Chroma
from embed import create_embeddings

load_dotenv(override=True)

embeddings = AzureOpenAIEmbeddings(
    azure_endpoint=os.environ["AZURE_OPENAI_ENDPOINT"],
    azure_deployment="text-embedding-3-small",
    openai_api_version=os.environ["OPENAI_API_VERSION"],
    api_key=os.environ["AZURE_OPENAI_API_KEY"],
)

def get_vectorstore() -> Chroma:
    persist_directory = "./chroma_db"
    collection_name = "sharp_kb"

    vectorstore = Chroma(
        collection_name=collection_name,
        persist_directory=persist_directory,
        embedding_function=embeddings,
    )
    doc_count = vectorstore._collection.count()

    if doc_count == 0:
        print("Knowledge base is empty. Creating embeddings...")
        create_embeddings(persist_directory=persist_directory, collection_name=collection_name)
        vectorstore = Chroma(
            collection_name=collection_name,
            persist_directory=persist_directory,
            embedding_function=embeddings,
        )
        doc_count = vectorstore._collection.count()

    print(f"Knowledge base loaded from {persist_directory} (docs={doc_count})")
    return vectorstore


vectorstore = get_vectorstore()

mcp = FastMCP(
    "SharpSupport",
    instructions="""
    Provides customer support for Sharp India electronics products.
    """
)


@mcp.tool
def search_knowledge_base(query: str) -> str:
    """Search the Sharp product knowledge base for relevant troubleshooting info, warranty, parts, or installation details."""
    docs = vectorstore.similarity_search(query, k=2)
    context = "\n\n".join([doc.page_content for doc in docs])
    return f"Retrieved context:\n{context}"


@mcp.tool
def create_support_ticket(
    user_email: str,
    issue_summary: str,
    product: str,
) -> str:
    """Create a support ticket and return confirmation details."""
    ticket_id = f"SHARP-{hash(user_email + issue_summary) % 100000:05d}"

    return (
        f"Ticket Created Successfully!\n"
        f"Ticket ID: {ticket_id}\n"
        f"Product: {product}\n"
        f"Issue: {issue_summary}\n"
        f"Customer Email: {user_email}\n"
        f"Status: Open\n"
        f"Confirmation email will be sent to {user_email}."
    )


if __name__ == "__main__":
    port = int(os.getenv("PORT", "9000"))
    mcp.run(transport="streamable-http", host="0.0.0.0", port=port)
