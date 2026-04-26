import os
import pickle
import jieba

from langchain_community.retrievers import BM25Retriever
from langchain_postgres import PGVector
from langchain_community.embeddings import HuggingFaceBgeEmbeddings
from langchain_classic.retrievers import EnsembleRetriever
from langchain_core.documents import Document

DB_CONNECTION="postgresql+psycopg://postgres:123456@localhost:5432/postgres"
BM25_CACHE_PATH=os.path.join(os.path.dirname(__file__),"../../data/bm25_index.pkl")


def jieba_preprocess(text: str) -> list[str]:
    return list(jieba.cut_for_search(text))
class LawGLMHybridRetriever:
    """
    【重构版】基于 PostgreSQL 物理持久化的企业级混合检索引擎
    """
    def __init__(self):
        print("🛠️ 正在连接 LawGLM 物理检索引擎...")

        # 1. 连接持久化的 PostgreSQL 稠密索引
        print(" -> [1/2] 直连 PostgreSQL 向量库 (Dense)...")
        self.embeddings=HuggingFaceBgeEmbeddings(
            model_name="BAAI/bge-large-zh-v1.5",
            model_kwargs={'device': 'cpu'},
            encode_kwargs={'normalize_embeddings': True},
        )
        self.pg_vectorstore=PGVector(
            embeddings=self.embeddings,
            collection_name="law_knowledge",
            connection=DB_CONNECTION,
            use_jsonb=True,
        )
        self.pg_retriever=self.pg_vectorstore.as_retriever(search_kwargs={"k":3})

        print(" -> [2/2] 加载本地 BM25 索引缓存 (Sparse)...")

        if os.path.exists(BM25_CACHE_PATH):
            with open(BM25_CACHE_PATH, "rb") as f:
                self.bm25_retriever=pickle.load(f)
        else:
            print("   [提示] 未找到 BM25 缓存，正在从 PG 库重建并持久化...")
            all_docs=self.pg_vectorstore.similarity_search("",k=100)
            self.bm25_retriever=BM25Retriever.from_documents(all_docs,preprocess_func=jieba_preprocess)
            self.bm25_retriever.k=3
            with open(BM25_CACHE_PATH, "wb") as f:
                pickle.dump(self.bm25_retriever, f)

        self.ensemble_retriever = EnsembleRetriever(
            retrievers=[self.bm25_retriever, self.pg_retriever],
            weights=[0.4, 0.6]
        )
        print("✅ 物理混合检索引擎准备就绪！")

    def search(self, query: str) -> list[Document]:
        return self.ensemble_retriever.invoke(query)
if __name__ == "__main__":

    retriever = LawGLMHybridRetriever()
    test_query = "按照规定，无故旷工被辞退有补偿吗？"
    print(f"\n🔍 用户提问: {test_query}\n")

    results = retriever.search(test_query)
    for i, doc in enumerate(results):
        print(f"🥇 最终召回 [{i + 1}]: {doc.page_content}")



