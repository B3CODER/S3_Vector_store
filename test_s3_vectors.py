"""
Amazon S3 Vectors Test Script with Voyage AI Embeddings
=========================================================
This script demonstrates how to use Amazon S3 Vectors - the new cloud storage with native vector support.

Requirements:
- Latest boto3 SDK (pip install boto3 --upgrade)
- Voyage AI SDK (pip install voyageai)
- AWS credentials configured with permissions for S3 Vectors
- Region must be one of: us-east-1, us-east-2, us-west-2, eu-central-1, ap-southeast-2

Reference: https://aws.amazon.com/blogs/aws/introducing-amazon-s3-vectors-first-cloud-storage-with-native-vector-support-at-scale/
"""

import boto3
import json
import os
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Try to import voyageai
try:
    import voyageai
    VOYAGE_AVAILABLE = True
except ImportError:
    VOYAGE_AVAILABLE = False
    print("⚠️  voyageai not installed. Run: pip install voyageai")

# Configuration
AWS_REGION = os.getenv("AWS_REGION", "us-west-2")
VECTOR_BUCKET_NAME = os.getenv("S3_VECTOR_BUCKET", "my-test-vector-bucket")
VECTOR_INDEX_NAME = os.getenv("S3_VECTOR_INDEX", "my-test-vector-index")
VOYAGE_API_KEY = os.getenv("VOYAGE_API_KEY", "")

VOYAGE_MODEL = "voyage-3-lite"  # Using lite for faster testing
EMBEDDING_DIMENSION = 512  # voyage-3-lite dimension


def validate_config():
    """Validate required configuration."""
    supported_regions = ["us-east-1", "us-east-2", "us-west-2", "eu-central-1", "ap-southeast-2"]
    
    if AWS_REGION not in supported_regions:
        print(f"❌ ERROR: Region '{AWS_REGION}' is NOT supported for S3 Vectors!")
        print(f"   Supported regions: {', '.join(supported_regions)}")
        return False
    
    if not VOYAGE_API_KEY or VOYAGE_API_KEY == "your_voyage_api_key_here":
        print("❌ ERROR: VOYAGE_API_KEY is not set in .env file!")
        return False
    
    return True


def get_s3vectors_client():
    """Initialize AWS S3 Vectors client."""
    return boto3.client('s3vectors', region_name=AWS_REGION)


def get_voyage_client():
    """Initialize Voyage AI client."""
    if not VOYAGE_AVAILABLE:
        raise ImportError("voyageai package is not installed")
    return voyageai.Client(api_key=VOYAGE_API_KEY)


def generate_embedding(voyage_client, text: str) -> list:
    """Generate vector embedding for text using Voyage AI."""
    result = voyage_client.embed(
        texts=[text],
        model=VOYAGE_MODEL,
        input_type="document"
    )
    return result.embeddings[0]


def generate_embeddings_batch(voyage_client, texts: list) -> list:
    """Generate vector embeddings for multiple texts using Voyage AI."""
    result = voyage_client.embed(
        texts=texts,
        model=VOYAGE_MODEL,
        input_type="document"
    )
    return result.embeddings


def create_vector_bucket(s3vectors_client, bucket_name: str):
    """Create a new vector bucket."""
    try:
        response = s3vectors_client.create_vector_bucket(
            vectorBucketName=bucket_name
        )
        print(f"✅ Created vector bucket: {bucket_name}")
        return response
    except s3vectors_client.exceptions.ConflictException:
        print(f"ℹ️  Vector bucket already exists: {bucket_name}")
        return None
    except Exception as e:
        if "ConflictException" in str(e) or "already exists" in str(e).lower():
            print(f"ℹ️  Vector bucket already exists: {bucket_name}")
            return None
        print(f"❌ Error creating vector bucket: {e}")
        raise


def create_vector_index(s3vectors_client, bucket_name: str, index_name: str, dimension: int):
    """Create a vector index within a vector bucket."""
    try:
        response = s3vectors_client.create_index(
            vectorBucketName=bucket_name,
            indexName=index_name,
            dimension=dimension,
            dataType='float32',  # Required: must be 'float32'
            distanceMetric='cosine'  # 'cosine' or 'euclidean'
        )
        print(f"✅ Created vector index: {index_name} (dimension: {dimension})")
        return response
    except s3vectors_client.exceptions.ConflictException:
        print(f"ℹ️  Vector index already exists: {index_name}")
        return None
    except Exception as e:
        if "ConflictException" in str(e) or "already exists" in str(e).lower():
            print(f"ℹ️  Vector index already exists: {index_name}")
            return None
        print(f"❌ Error creating vector index: {e}")
        raise


def insert_vectors(s3vectors_client, bucket_name: str, index_name: str, vectors_data: list):
    """Insert vectors with metadata into the vector index."""
    response = s3vectors_client.put_vectors(
        vectorBucketName=bucket_name,
        indexName=index_name,
        vectors=vectors_data
    )
    print(f"✅ Inserted {len(vectors_data)} vectors into index: {index_name}")
    return response


def query_vectors(s3vectors_client, bucket_name: str, index_name: str, 
                  query_embedding: list, top_k: int = 5, filter_dict: dict = None):
    """Query vectors from the index using similarity search."""
    params = {
        "vectorBucketName": bucket_name,
        "indexName": index_name,
        "queryVector": {"float32": query_embedding},
        "topK": top_k,
        "returnDistance": True,
        "returnMetadata": True
    }
    
    if filter_dict:
        params["filter"] = filter_dict
    
    response = s3vectors_client.query_vectors(**params)
    return response.get("vectors", [])


def list_vectors(s3vectors_client, bucket_name: str, index_name: str):
    """List all vectors in the index."""
    response = s3vectors_client.list_vectors(
        vectorBucketName=bucket_name,
        indexName=index_name
    )
    return response.get("vectors", [])


def delete_vector(s3vectors_client, bucket_name: str, index_name: str, vector_key: str):
    """Delete a vector from the index."""
    response = s3vectors_client.delete_vectors(
        vectorBucketName=bucket_name,
        indexName=index_name,
        keys=[vector_key]
    )
    print(f"✅ Deleted vector: {vector_key}")
    return response


def main():
    """Main test function demonstrating S3 Vectors capabilities."""
    print("=" * 70)
    print("🚀 Amazon S3 Vectors Test Script (with Voyage AI Embeddings)")
    print("=" * 70)
    print(f"Region: {AWS_REGION}")
    print(f"Vector Bucket: {VECTOR_BUCKET_NAME}")
    print(f"Vector Index: {VECTOR_INDEX_NAME}")
    print(f"Embedding Model: {VOYAGE_MODEL} (dimension: {EMBEDDING_DIMENSION})")
    print("=" * 70 + "\n")
    
    # Validate configuration
    if not validate_config():
        print("\n❌ Configuration validation failed. Please fix the issues above.")
        return
    
    # Initialize clients
    print("📡 Initializing clients...")
    s3vectors = get_s3vectors_client()
    voyage = get_voyage_client()
    print("✅ Clients initialized\n")
    
    # Step 1: Create Vector Bucket
    print("📦 Step 1: Creating Vector Bucket...")
    create_vector_bucket(s3vectors, VECTOR_BUCKET_NAME)
    print()
    
    # Step 2: Create Vector Index
    print("📊 Step 2: Creating Vector Index...")
    create_vector_index(s3vectors, VECTOR_BUCKET_NAME, VECTOR_INDEX_NAME, EMBEDDING_DIMENSION)
    print()
    
    # Step 3: Generate embeddings for sample data
    print("🔢 Step 3: Generating embeddings for sample data using Voyage AI...")
    sample_texts = [
        "Star Wars: A farm boy joins rebels to fight an evil empire in space",
        "Jurassic Park: Scientists create dinosaurs in a theme park that goes wrong",
        "Finding Nemo: A father fish searches the ocean to find his lost son",
        "The Matrix: A hacker discovers reality is a simulation controlled by machines",
        "Titanic: A love story unfolds on the ill-fated maiden voyage of the Titanic",
        "Inception: A thief steals secrets by entering people's dreams"
    ]
    
    # Batch generate embeddings for efficiency
    embeddings = generate_embeddings_batch(voyage, sample_texts)
    print(f"✅ Generated {len(embeddings)} embeddings (dimension: {len(embeddings[0])})\n")
    
    # Step 4: Insert vectors with metadata
    print("💾 Step 4: Inserting vectors into index...")
    genres = ["scifi", "scifi", "family", "scifi", "romance", "scifi"]
    vectors_data = []
    
    for i, (text, embedding, genre) in enumerate(zip(sample_texts, embeddings, genres)):
        vectors_data.append({
            "key": f"movie_{i+1}",
            "data": {"float32": embedding},
            "metadata": {
                "id": f"movie_{i+1}",
                "source_text": text,
                "genre": genre,
                "inserted_at": datetime.now().isoformat()
            }
        })
    
    insert_vectors(s3vectors, VECTOR_BUCKET_NAME, VECTOR_INDEX_NAME, vectors_data)
    print()
    
    # Step 5: Query vectors (semantic search)
    print("🔍 Step 5: Performing semantic search...")
    query_text = "List movies about adventures in space"
    print(f"  Query: '{query_text}'")
    
    # Generate query embedding with query input type
    query_result = voyage.embed(
        texts=[query_text],
        model=VOYAGE_MODEL,
        input_type="query"
    )
    query_embedding = query_result.embeddings[0]
    
    # Query without filter
    print("\n  Results (all genres):")
    results = query_vectors(s3vectors, VECTOR_BUCKET_NAME, VECTOR_INDEX_NAME, query_embedding, top_k=3)
    for result in results:
        print(f"    - {result['metadata']['source_text']}")
        print(f"      Distance: {result.get('distance', 'N/A'):.4f}, Genre: {result['metadata']['genre']}")
    
    # Query with filter
    print("\n  Results (scifi only):")
    results_filtered = query_vectors(
        s3vectors, VECTOR_BUCKET_NAME, VECTOR_INDEX_NAME, 
        query_embedding, top_k=3, filter_dict={"genre": "scifi"}
    )
    for result in results_filtered:
        print(f"    - {result['metadata']['source_text']}")
        print(f"      Distance: {result.get('distance', 'N/A'):.4f}, Genre: {result['metadata']['genre']}")
    print()
    
    # Step 6: List all vectors
    print("📋 Step 6: Listing all vectors in index...")
    all_vectors = list_vectors(s3vectors, VECTOR_BUCKET_NAME, VECTOR_INDEX_NAME)
    print(f"  Total vectors in index: {len(all_vectors)}")
    for v in all_vectors:
        print(f"    - Key: {v.get('key', 'N/A')}")
    print()
    
    print("=" * 70)
    print("✅ All tests completed successfully!")
    print("=" * 70)
    
    # Cleanup prompt
    cleanup = input("\n🗑️  Do you want to delete the test data? (y/n): ")
    if cleanup.lower() == 'y':
        print("\n🧹 Cleaning up...")
        for v in all_vectors:
            delete_vector(s3vectors, VECTOR_BUCKET_NAME, VECTOR_INDEX_NAME, v['key'])
        
        # Delete index
        try:
            s3vectors.delete_index(
                vectorBucketName=VECTOR_BUCKET_NAME,
                indexName=VECTOR_INDEX_NAME
            )
            print(f"✅ Deleted vector index: {VECTOR_INDEX_NAME}")
        except Exception as e:
            print(f"⚠️  Error deleting index: {e}")
        
        # Delete bucket
        try:
            s3vectors.delete_vector_bucket(
                vectorBucketName=VECTOR_BUCKET_NAME
            )
            print(f"✅ Deleted vector bucket: {VECTOR_BUCKET_NAME}")
        except Exception as e:
            print(f"⚠️  Error deleting bucket: {e}")
        
        print("✅ Cleanup completed!")


if __name__ == "__main__":
    main()
