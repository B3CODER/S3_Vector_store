# Amazon S3 Vectors Test & Explorer

This folder contains scripts for testing and exploring **Amazon S3 Vectors** - the first cloud storage with native vector support at scale.

## What is Amazon S3 Vectors?

Amazon S3 Vectors is a purpose-built durable vector storage solution that:
- Reduces total cost of storing and querying vectors by up to **90%**
- Provides **subsecond query performance**
- Natively integrates with Amazon Bedrock Knowledge Bases, SageMaker, and OpenSearch

## Key Concepts

| Concept | Description |
|---------|-------------|
| **Vector Bucket** | A new S3 bucket type dedicated to storing vector data |
| **Vector Index** | Organizes vectors within a bucket for similarity search (up to 10,000 per bucket) |
| **Vectors** | Numerical representations of data with optional metadata |
| **Distance Metric** | Cosine or Euclidean for measuring similarity |

## Prerequisites

### 1. AWS Account & Region
S3 Vectors is in preview in these regions:
- US East (N. Virginia) - `us-east-1`
- US East (Ohio) - `us-east-2`
- US West (Oregon) - `us-west-2`
- Europe (Frankfurt) - `eu-central-1`
- Asia Pacific (Sydney) - `ap-southeast-2`

### 2. AWS Credentials
Configure your AWS credentials using one of:
- AWS CLI: `aws configure`
- Environment variables
- IAM role (if running on EC2/Lambda)

### 3. API Keys
- **Voyage AI API Key**: Required for generating embeddings. Get it from [Voyage AI Dashboard](https://dashboard.voyageai.com/).

### 4. IAM Permissions
Your AWS user/role needs permissions for:
- `s3vectors:*` - S3 Vectors operations

### 5. Python Dependencies
```bash
pip install -r requirements.txt
```

## Usage

### 1. Setup Environment
```bash
# Copy and configure environment variables
cp .env.example .env
# Edit .env with your settings (AWS_REGION, VOYAGE_API_KEY, etc.)
```

### 2. Run the Test Script
This script performs a full end-to-end test including resource creation, embedding generation, vector insertion, and semantic search.

```bash
python test_s3_vectors.py
```

#### What the Test Does:
1. **Creates a Vector Bucket** - New S3 bucket type for vectors
2. **Creates a Vector Index** - With 512 dimensions (Voyage-3-lite size)
3. **Generates Embeddings** - Uses **Voyage AI** (`voyage-3-lite`)
4. **Inserts Vectors** - 6 sample movie descriptions with metadata
5. **Performs Semantic Search** - Queries with and without filters
6. **Lists Vectors** - Shows all vectors in the index
7. **Optional Cleanup** - Deletes test resources

### 3. Run the Explorer Script
This script allows you to browse all your S3 Vectors resources (Buckets, Indexes, and Vectors) in your region.

```bash
python explore_s3_vectors.py
```

#### Explorer Options:
- **View all**: Lists all buckets, their indexes, and vector keys.
- **View all with metadata**: Includes detailed metadata for each vector.

## Sample Output (Test Script)

```
🚀 Amazon S3 Vectors Test Script (with Voyage AI Embeddings)
==================================================
Region: us-west-2
Vector Bucket: my-test-vector-bucket
Vector Index: my-test-vector-index
Embedding Model: voyage-3-lite (dimension: 512)

📦 Step 1: Creating Vector Bucket...
✅ Created vector bucket: my-test-vector-bucket

📊 Step 2: Creating Vector Index...
✅ Created vector index: my-test-vector-index (dimension: 512)

🔢 Step 3: Generating embeddings for sample data using Voyage AI...
✅ Generated 6 embeddings (dimension: 512)

💾 Step 4: Inserting vectors into index...
✅ Inserted 6 vectors into index: my-test-vector-index

🔍 Step 5: Performing semantic search...
  Query: 'List movies about adventures in space'

  Results (all genres):
    - Star Wars: A farm boy joins rebels to fight an evil empire in space
      Distance: 0.8234, Genre: scifi
    - The Matrix: A hacker discovers reality is a simulation controlled by machines
      Distance: 0.6451, Genre: scifi
```

## Integration Options

### Amazon Bedrock Knowledge Bases
S3 Vectors integrates directly with Bedrock Knowledge Bases for RAG applications:
1. Go to Amazon Bedrock Console → Knowledge Bases
2. Create new knowledge base
3. Select "Amazon S3 Vectors" as vector store
4. Choose existing or create new vector bucket/index

## Resources

- [AWS Blog Announcement](https://aws.amazon.com/blogs/aws/introducing-amazon-s3-vectors-first-cloud-storage-with-native-vector-support-at-scale/)
- [S3 Vector Buckets Documentation](https://docs.aws.amazon.com/AmazonS3/latest/userguide/s3-vectors-buckets.html)
- [S3 Vectors Embed CLI](https://github.com/awslabs/s3vectors-embed-cli)
- [Voyage AI Documentation](https://docs.voyageai.com/)

## Troubleshooting

### "UnrecognizedClientException"
- Make sure you're using the latest boto3: `pip install boto3 --upgrade`
- S3 Vectors client (`s3vectors`) requires boto3 >= 1.35.0

### "AccessDeniedException"
- Check your IAM permissions include `s3vectors:*`

### "VectorBucketNotFound"
- Verify you're in a supported preview region
- Check bucket name is correct and exists
