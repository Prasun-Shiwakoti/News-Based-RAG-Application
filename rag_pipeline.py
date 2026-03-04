import os
import json
import chromadb

from ollama import Client
from langchain_text_splitters import RecursiveCharacterTextSplitter

from utility_functions import hash_text, check_embedding_exist

class RAG_Pipeline:
    def __init__(self, chunk_size=200, chunk_overlap=50, verbose=False, generation_model="qwen2.5:3b", model_endpoint="http://localhost:11434"):
        self.client = chromadb.PersistentClient()
        self.remote_client = Client(host=model_endpoint)
        self.collection = self.client.get_or_create_collection(name="news_articles")
        self.text_splitter = RecursiveCharacterTextSplitter(chunk_size=chunk_size, 
        chunk_overlap=chunk_overlap, separators=["\n", "."])
        self.verbose = verbose
        self.generation_model = generation_model

        self.system_prompt = """
        You are a helpful assistant. Answer the question based on the context provided. 
        Rules:
         - Use the information in the context to form your answer.
         - If context does not have enough information just say "I don't know".
         - Do NOT mention the phrases like: according to the text, based on the context.
         - Try to keep answer short, concise, to the point but also informative.
        """

        self.PROMPT_TEMPLATE = """
        Context: {context}
        Question: {query}
        Answer:
        """

    def build_database(self, json_path="news_articles.json"):
        with open(json_path, "r", encoding="utf-8") as f:
            news_articles = json.load(f)
            
            for i, portal in enumerate(news_articles["portals"]):
                if self.verbose:
                    print(f"Processing portal {i+1}/{len(news_articles['portals'])}: {portal['name']}")
                
                for j, article in enumerate(portal["articles"]):
                    if self.verbose:
                        print(f"\tProcessing article {j+1}/{len(portal['articles'])}: {article['title']}")
                    
                    content = article["content"]
                    sentences = self.text_splitter.split_text(content)
                    
                    for k, sentence in enumerate(sentences):
                        # cleaning sentence
                        sentence = sentence.strip()
                        if sentence[0] == '.':
                            sentence = sentence[1:].strip()

                        if self.verbose:
                            print(f"\t\tProcessing sentence {k+1}/{len(sentences)}: {sentence[:30]}...")
                        if not check_embedding_exist(self.collection, sentence):
                            response = self.remote_client.embed(model="nomic-embed-text", input=f"search_document: {sentence}")
                            embedding = response["embeddings"][0]

                            self.collection.add(
                                ids=[hash_text(sentence)],
                                embeddings=[embedding],
                                documents=[sentence],
                                metadatas=[{"title": article["title"], "portal": portal["name"]}],
                            )
                        else:
                            if self.verbose:
                                print(f"\t\t\tSkipping existing sentence: {sentence[:30]}...")
            if self.verbose:    
                print("Database built successfully!")

    def query_database(self, query, n_results=5):
        query_embed = self.remote_client.embed(model="nomic-embed-text", input=f"query: {query}")["embeddings"][0]
        results = self.collection.query(query_embeddings=[query_embed], n_results=n_results)

        # print(f"\nQuestion: {query}")
        # for i in range(len(results["documents"][0])):
        #     print(f'\n Title : {results["metadatas"][0][i]["title"]}\nSource: {results["metadatas"][0][i]["portal"]}\n{results["documents"][0][i]} ')

        return results
    
    def generate_answer(self, query, context):
        prompt = self.PROMPT_TEMPLATE.format(context=context, query=query)
        response = self.remote_client.chat(
            model=self.generation_model, 
            messages=[
                {"role": "system", "content": self.system_prompt}, 
                {"role": "user", "content": prompt}
            ],
            options={
                "temperature": 0.2
            }
        )
        return response["message"]["content"]
    
   
class RAG_App:
    def __init__(self, chunk_size=200, chunk_overlap=50, json_path="news_articles.json", generation_model="qwen2.5:3b", verbose=False, model_endpoint="http://localhost:11434"):
        self.pipeline = RAG_Pipeline(chunk_size=chunk_size, chunk_overlap=chunk_overlap, verbose=verbose, generation_model=generation_model, model_endpoint=model_endpoint)
        self.pipeline.build_database(json_path=json_path)
        self.generation_model = generation_model
        self.verbose = verbose

    def run(self, show_context=False):
        while True:
            query = input("\nEnter your question (or 'exit' to quit): ")
            if query.lower() in ["exit", "quit"]:
                print("Exiting the RAG App. Goodbye!")
                break

            results = self.pipeline.query_database(query)
            
            context = "\n==========\n".join(results["documents"][0])

            answer = self.pipeline.generate_answer(query, context)
            
            if show_context:
                print(f"\nContext: {context}")
            print(f"\nQuestion: {query}\nAnswer: {answer}")
