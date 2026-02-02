"""
S3 Vectors Explorer - View all buckets, indexes, and vectors
"""

import boto3
import os
from dotenv import load_dotenv
import json

load_dotenv()

AWS_REGION = os.getenv("AWS_REGION", "us-west-2")

def get_client():
    return boto3.client('s3vectors', region_name=AWS_REGION)

def list_all_vector_buckets(client):
    """List all vector buckets."""
    print("\n" + "=" * 70)
    print("📦 VECTOR BUCKETS")
    print("=" * 70)
    
    try:
        response = client.list_vector_buckets()
        buckets = response.get('vectorBuckets', [])
        
        if not buckets:
            print("  No vector buckets found.")
            return []
        
        for bucket in buckets:
            print(f"\n  🪣 Bucket: {bucket.get('vectorBucketName', 'N/A')}")
            print(f"     ARN: {bucket.get('vectorBucketArn', 'N/A')}")
            print(f"     Created: {bucket.get('creationDate', 'N/A')}")
        
        return buckets
    except Exception as e:
        print(f"  ❌ Error listing buckets: {e}")
        return []

def list_indexes_in_bucket(client, bucket_name):
    """List all indexes in a bucket with full details."""
    print(f"\n  📊 INDEXES in '{bucket_name}':")
    print("  " + "-" * 50)
    
    try:
        response = client.list_indexes(vectorBucketName=bucket_name)
        indexes = response.get('indexes', [])
        
        if not indexes:
            print("    No indexes found in this bucket.")
            return []
        
        detailed_indexes = []
        for index in indexes:
            index_name = index.get('indexName')
            
            # Get full index details using get_index API
            try:
                response = client.get_index(
                    vectorBucketName=bucket_name,
                    indexName=index_name
                )
                # The actual data is inside 'index' key!
                detail = response.get('index', {})
                
                print(f"\n    📁 Index: {index_name}")
                print(f"       Dimension: {detail.get('dimension', 'N/A')}")
                print(f"       Distance Metric: {detail.get('distanceMetric', 'N/A')}")
                print(f"       Data Type: {detail.get('dataType', 'N/A')}")
                # print(f"       Encryption: {detail.get('encryptionConfiguration', {}).get('sseType', 'N/A')}")
                # print(f"       ARN: {detail.get('indexArn', 'N/A')}")
                print(f"       Created: {detail.get('creationTime', 'N/A')}")
                
                detailed_indexes.append({**index, **detail})
            except Exception as e:
                print(f"\n    📁 Index: {index_name}")
                print(f"       ⚠️ Could not get details: {e}")
                detailed_indexes.append(index)
        
        return detailed_indexes
    except Exception as e:
        print(f"    ❌ Error listing indexes: {e}")
        return []

def list_vectors_in_index(client, bucket_name, index_name, show_data=False):
    """List all vectors in an index."""
    print(f"\n    🔢 VECTORS in '{index_name}':")
    print("    " + "-" * 46)
    
    try:
        response = client.list_vectors(
            vectorBucketName=bucket_name,
            indexName=index_name
        )
        vectors = response.get('vectors', [])
        
        if not vectors:
            print("      No vectors found in this index.")
            return []
        
        print(f"      Total vectors: {len(vectors)}")
        
        for v in vectors:
            key = v.get('key', 'N/A')
            print(f"\n      🔑 Key: {key}")
            
            # Get full vector data if requested
            if show_data:
                try:
                    vector_detail = client.get_vectors(
                        vectorBucketName=bucket_name,
                        indexName=index_name,
                        keys=[key],
                        returnData=False,  # Set to True to see actual vector values
                        returnMetadata=True
                    )
                    for vd in vector_detail.get('vectors', []):
                        metadata = vd.get('metadata', {})
                        if metadata:
                            print(f"         Metadata: {json.dumps(metadata, indent=12, default=str)}")
                except Exception as e:
                    print(f"         Error getting details: {e}")
        
        return vectors
    except Exception as e:
        print(f"      ❌ Error listing vectors: {e}")
        return []

def explore_all(show_vector_data=False):
    """Explore all S3 Vectors resources."""
    print("\n" + "🔍 " + "=" * 67)
    print("   S3 VECTORS EXPLORER")
    print("   Region: " + AWS_REGION)
    print("=" * 70)
    
    client = get_client()
    
    # List all buckets
    buckets = list_all_vector_buckets(client)
    
    # For each bucket, list indexes
    for bucket in buckets:
        bucket_name = bucket.get('vectorBucketName')
        if bucket_name:
            indexes = list_indexes_in_bucket(client, bucket_name)
            
            # For each index, list vectors
            for index in indexes:
                index_name = index.get('indexName')
                if index_name:
                    list_vectors_in_index(client, bucket_name, index_name, show_data=show_vector_data)
    
    print("\n" + "=" * 70)
    print("✅ Exploration complete!")
    print("=" * 70 + "\n")

def main():
    print("\nS3 Vectors Explorer")
    print("-" * 30)
    print("1. View all (buckets, indexes, vector keys)")
    print("2. View all with metadata")
    print("3. Exit")
    
    choice = input("\nChoice: ").strip()
    
    if choice == "1":
        explore_all(show_vector_data=False)
    elif choice == "2":
        explore_all(show_vector_data=True)
    else:
        print("Exiting...")

if __name__ == "__main__":
    main()
