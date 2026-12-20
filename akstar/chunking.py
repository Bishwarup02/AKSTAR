from langchain_text_splitters import ( RecursiveCharacterTextSplitter)

def chunk_records( records: list[dict[str, object]], chunk_size: int = 800,
                  chunk_overlap: int = 150 ) -> list[dict[str, object]]:

    splitter = RecursiveCharacterTextSplitter(
    chunk_size=chunk_size,
    chunk_overlap=chunk_overlap
    )

    chunked_records=[]
    
    for record in records:

        text=record["text"]

        chunks=splitter.split_text(text)

        for i,chunk in enumerate(chunks):
            chunked_records.append({
                "id":f"{record["id"]}_{i}",
                "text":chunk,
                "metadata":{
                    "parent_id":record["id"],
                    "chunk_index":i,
                    **record["metadata"]
                }
            })
    return chunked_records