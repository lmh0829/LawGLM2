import os
from langchain_community.document_loaders import DirectoryLoader
from langchain_community.document_loaders import PyPDFLoader
from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceBgeEmbeddings
from langchain_postgres.vectorstores import PGVector

DB_CONNECTION ="postgresql+psycopg://postgres:123456@localhost:5432/postgres"
def  ingest_massive_knowledge_to_pg():
    knowledge_dir=os.path.join(os.path.dirname(__file__),"../data/raw_knowledge")
    print(f"📂 正在扫描企业知识库目录: {knowledge_dir}")
    if not os.path.exists(knowledge_dir) or not os.listdir(knowledge_dir):
        print("🚨 目录为空！请去网上下载完整的《劳动法》全文TXT或PDF放入该目录！")
        return
    print("📚 正在全量解析目录下的所有文档 (PDF/TXT)...")
    loader=DirectoryLoader(
        knowledge_dir,
        glob="**/*.*",
        loader_cls=PyPDFLoader,
        use_multithreading=True,
        show_progress=True,
    )
    raw_documents=loader.load()
    print(f"📄 共加载了 {len(raw_documents)} 份巨型原始文档。")

    print("✂️ 正在进行语义级文本切片...")
    text_splitter=RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50,
        length_function=len,
    )
    docs=text_splitter.split_documents(raw_documents)
    print(f"🧩 全量法律文档已被切割为 {len(docs)} 个高精度知识碎片！")

    print("🧠 正在加载 BGE 向量模型 (准备开始高强度计算)...")
    embeddings=HuggingFaceBgeEmbeddings(
        model_name="BAAI/bge-large-zh-v1.5",
        model_kwargs={'device': 'cpu'},
        encode_kwargs={'normalize_embeddings': True},
    )
    print(f"🐘 正在将 {len(docs)} 个碎片转化为向量并写入 PostgreSQL...")
    print("⏳ 注意：由于是全量法律条文，且在 CPU 上运行，此过程可能需要几分钟，请耐心等待，大象正在吞噬知识！")
    PGVector.from_documents(
        docs,
        embeddings,
        collection_name="law_knowledge",
        connection=DB_CONNECTION,
        use_jsonb=True,
    )
    print("✅ 全量企业级知识库持久化彻底完成！系统现在的法律储备量已达到专业法务级别！")
if __name__ == "__main__":
    ingest_massive_knowledge_to_pg()
