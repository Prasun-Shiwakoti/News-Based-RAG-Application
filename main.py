from rag_pipeline import RAG_App

if __name__ == "__main__":
    localhost_endpoint = "http://localhost:11434"
    local_model = "qwen2.5:3b"

    remote_endpoint = "172.16.8.170"
    remote_model = "qwen3:4b-q4_K_M"
    
    rag_app = RAG_App(
        chunk_size=200, 
        chunk_overlap=50, 
        json_path="news_articles.json", 
        generation_model=remote_model,
        verbose=False,
        model_endpoint=remote_endpoint
    )
    
    rag_app.run(show_context=True)