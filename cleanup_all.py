"""
S3 Vectors Cleanup Script - Delete Everything
==============================================
This script will:
1. Delete all vectors in the index
2. Delete the index
3. Delete the vector bucket
"""

import boto3
import os
from dotenv import load_dotenv

load_dotenv()

AWS_REGION = os.getenv("AWS_REGION", "us-west-2").strip()
VECTOR_BUCKET_NAME = os.getenv("S3_VECTOR_BUCKET", "test-vector-bucket").strip()
VECTOR_INDEX_NAME = os.getenv("S3_VECTOR_INDEX", "test-vector-index").strip()


def get_client():
    return boto3.client('s3vectors', region_name=AWS_REGION)


def delete_all_vectors(client, bucket_name, index_name):
    """Delete all vectors from an index."""
    print(f"\n🗑️  Deleting all vectors from index '{index_name}'...")
    
    try:
        # List all vectors first
        response = client.list_vectors(
            vectorBucketName=bucket_name,
            indexName=index_name
        )
        vectors = response.get('vectors', [])
        
        if not vectors:
            print("   No vectors found in index.")
            return True
        
        print(f"   Found {len(vectors)} vectors to delete...")
        
        # Delete all vectors
        keys = [v.get('key') for v in vectors if v.get('key')]
        if keys:
            client.delete_vectors(
                vectorBucketName=bucket_name,
                indexName=index_name,
                keys=keys
            )
            print(f"   ✅ Deleted {len(keys)} vectors")
        
        return True
    except Exception as e:
        print(f"   ❌ Error deleting vectors: {e}")
        return False


def delete_index(client, bucket_name, index_name):
    """Delete a vector index."""
    print(f"\n🗑️  Deleting index '{index_name}'...")
    
    try:
        client.delete_index(
            vectorBucketName=bucket_name,
            indexName=index_name
        )
        print(f"   ✅ Deleted index: {index_name}")
        return True
    except client.exceptions.ResourceNotFoundException:
        print(f"   ℹ️  Index not found (already deleted or doesn't exist)")
        return True
    except Exception as e:
        if "ResourceNotFoundException" in str(e) or "not found" in str(e).lower():
            print(f"   ℹ️  Index not found (already deleted or doesn't exist)")
            return True
        print(f"   ❌ Error deleting index: {e}")
        return False


def delete_all_indexes(client, bucket_name):
    """Delete all indexes in a bucket."""
    print(f"\n📊 Checking for all indexes in bucket '{bucket_name}'...")
    
    try:
        response = client.list_indexes(vectorBucketName=bucket_name)
        indexes = response.get('indexes', [])
        
        if not indexes:
            print("   No indexes found in bucket.")
            return True
        
        print(f"   Found {len(indexes)} indexes to delete...")
        
        for index in indexes:
            index_name = index.get('indexName')
            if index_name:
                # First delete all vectors in the index
                delete_all_vectors(client, bucket_name, index_name)
                # Then delete the index
                delete_index(client, bucket_name, index_name)
        
        return True
    except Exception as e:
        print(f"   ❌ Error listing indexes: {e}")
        return False


def delete_bucket(client, bucket_name):
    """Delete a vector bucket."""
    print(f"\n🗑️  Deleting bucket '{bucket_name}'...")
    
    try:
        client.delete_vector_bucket(
            vectorBucketName=bucket_name
        )
        print(f"   ✅ Deleted bucket: {bucket_name}")
        return True
    except client.exceptions.ResourceNotFoundException:
        print(f"   ℹ️  Bucket not found (already deleted or doesn't exist)")
        return True
    except Exception as e:
        if "ResourceNotFoundException" in str(e) or "not found" in str(e).lower():
            print(f"   ℹ️  Bucket not found (already deleted or doesn't exist)")
            return True
        print(f"   ❌ Error deleting bucket: {e}")
        return False


def cleanup_everything():
    """Delete all vectors, indexes, and the bucket."""
    print("=" * 70)
    print("🧹 S3 VECTORS COMPLETE CLEANUP")
    print("=" * 70)
    print(f"Region: {AWS_REGION}")
    print(f"Bucket: {VECTOR_BUCKET_NAME}")
    print(f"Index:  {VECTOR_INDEX_NAME}")
    print("=" * 70)
    
    # Confirm before proceeding
    confirm = input("\n⚠️  This will DELETE EVERYTHING. Are you sure? (y/yes): ").strip().lower()
    if confirm not in ['y', 'yes']:
        print("Aborted. Nothing was deleted.")
        return
    
    client = get_client()
    
    # Step 1: Delete all indexes (and their vectors) in the bucket
    delete_all_indexes(client, VECTOR_BUCKET_NAME)
    
    # Step 2: Delete the bucket
    delete_bucket(client, VECTOR_BUCKET_NAME)
    
    print("\n" + "=" * 70)
    print("✅ CLEANUP COMPLETE!")
    print("=" * 70)


def list_what_exists():
    """Show what currently exists."""
    print("\n" + "=" * 70)
    print("📋 CURRENT S3 VECTORS RESOURCES")
    print("=" * 70)
    
    client = get_client()
    
    try:
        response = client.list_vector_buckets()
        buckets = response.get('vectorBuckets', [])
        
        if not buckets:
            print("\n  No vector buckets found.")
        else:
            for bucket in buckets:
                bucket_name = bucket.get('vectorBucketName', 'N/A')
                print(f"\n  📦 Bucket: {bucket_name}")
                
                # List indexes in this bucket
                try:
                    idx_response = client.list_indexes(vectorBucketName=bucket_name)
                    indexes = idx_response.get('indexes', [])
                    
                    if not indexes:
                        print("      No indexes")
                    else:
                        for idx in indexes:
                            idx_name = idx.get('indexName', 'N/A')
                            print(f"      📊 Index: {idx_name}")
                            
                            # Count vectors
                            try:
                                vec_response = client.list_vectors(
                                    vectorBucketName=bucket_name,
                                    indexName=idx_name
                                )
                                vec_count = len(vec_response.get('vectors', []))
                                print(f"         Vectors: {vec_count}")
                            except Exception:
                                print("         Vectors: (error counting)")
                except Exception as e:
                    print(f"      Error listing indexes: {e}")
    except Exception as e:
        print(f"  Error listing buckets: {e}")
    
    print("\n" + "=" * 70)


def main():
    print("\n🧹 S3 Vectors Cleanup Tool")
    print("-" * 30)
    print("1. Show what exists")
    print("2. DELETE EVERYTHING (bucket + index + vectors)")
    print("3. Exit")
    
    choice = input("\nChoice: ").strip()
    
    if choice == "1":
        list_what_exists()
    elif choice == "2":
        cleanup_everything()
    else:
        print("Exiting...")


if __name__ == "__main__":
    main()
