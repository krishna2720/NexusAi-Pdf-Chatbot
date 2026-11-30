from qdrant_client import QdrantClient
from qdrant_client.models import Distance
from qdrant_client.models import PointStruct
from qdrant_client.models import VectorParams
from app.config import COLLECTION_NAME
from app.config import EMBEDDING_SIZE
from app.config import QDRANT_API_KEY
from app.config import QDRANT_URL
qdrant_client = None
def get_client():
    global qdrant_client
    if qdrant_client is None:
        qdrant_client = QdrantClient(url=QDRANT_URL, api_key=QDRANT_API_KEY)
    return qdrant_client
def reset_collection():
    client = get_client()
    collection_exists = client.collection_exists(COLLECTION_NAME)
    if collection_exists:
        client.delete_collection(COLLECTION_NAME)
    client.create_collection(
        collection_name=COLLECTION_NAME,
        vectors_config=VectorParams(size=EMBEDDING_SIZE, distance=Distance.COSINE)
    )
def save_chunks(chunks, vectors, filename):
    client = get_client()
    points = []
    index = 0
    for chunk in chunks:
        point = PointStruct(
            id=index,
            vector=vectors[index],
            payload={
                "text": chunk["text"],
                "page_number": chunk["page_number"],
                "filename": filename
            }
        )
        points.append(point)
        index = index + 1
    batch_size = 100
    start = 0
    while start < len(points):
        batch = points[start:start + batch_size]
        client.upsert(collection_name=COLLECTION_NAME, points=batch)
        start = start + batch_size
def search_similar(query_vector, top_k):
    client = get_client()
    response = client.query_points(
        collection_name=COLLECTION_NAME,
        query=query_vector,
        limit=top_k
    )
    results = []
    for point in response.points:
        result = {
            "text": point.payload["text"],
            "page_number": point.payload["page_number"],
            "score": point.score
        }
        results.append(result)
    return results
def has_documents():
    client = get_client()
    collection_exists = client.collection_exists(COLLECTION_NAME)
    if not collection_exists:
        return False
    count_result = client.count(collection_name=COLLECTION_NAME, exact=True)
    if count_result.count == 0:
        return False
    return True
