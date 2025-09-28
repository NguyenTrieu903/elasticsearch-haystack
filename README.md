# Elasticsearch-Powered Question Answering System

A comprehensive Question Answering system built with Elasticsearch and Haystack, designed to process Vietnamese Q&A data from Excel files and provide intelligent responses using BERT-based models.

## 🚀 Features

- **Elasticsearch Integration**: Uses Elasticsearch as the document store for efficient text retrieval
- **Haystack Framework**: Leverages Haystack's powerful NLP pipelines
- **Excel Data Processing**: Processes Vietnamese Q&A data from Excel files
- **BM25 Retrieval**: Uses BM25 algorithm for relevant document retrieval
- **BERT-based Reading**: Employs BERT model for accurate answer extraction
- **Interactive Interface**: Provides both batch and interactive query modes
- **Vietnamese Language Support**: Optimized for Vietnamese text processing

## 📋 Prerequisites

- Python 3.10+
- Docker (for Elasticsearch)
- Conda or pip package manager

## 🔧 Installation

### 1. Create Conda Environment

```bash
conda create -n elasticsearch_haystack python=3.10 -y
conda activate elasticsearch_haystack
```

### 2. Install Dependencies

```bash
conda activate elasticsearch_haystack && pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu

conda activate elasticsearch_haystack && pip install farm-haystack[inference]

conda activate elasticsearch_haystack && pip install "transformers<4.21.0" "torch<1.12"

conda activate elasticsearch_haystack && pip install "numpy<2.0"



pip install -r requirements.txt
```

### 3. Start Elasticsearch

```bash
docker run -p 127.0.0.1:9200:9200 -p 127.0.0.1:9300:9300 -e "discovery.type=single-node" docker.elastic.co/elasticsearch/elasticsearch:7.17.9
```

## 📊 Data Format

The system expects an Excel file (`traning.xlsx`) with the following structure:

| Câu hỏi | Trả lời |
|---------|---------|
| Question 1 | Answer 1 |
| Question 2 | Answer 2 |

## 🏃‍♂️ Usage

### Run the Complete System

```bash
python main.py
```

This will:
1. Check Elasticsearch connection
2. Process the Excel training data
3. Index documents in Elasticsearch
4. Initialize the QA pipeline
5. Run example queries
6. Enter interactive mode for custom questions

### Example Queries

```python
# The system can handle queries like:
- "The Fucoidan là gì?"
- "Công dụng của sản phẩm"
- "Sản phẩm có điểm nổi bật gì?"
```

## 🏗️ Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Excel File    │───▶│   Data Processor │───▶│  Elasticsearch  │
│  (traning.xlsx) │    │    (Pandas)      │    │ (Document Store)│
└─────────────────┘    └──────────────────┘    └─────────────────┘
                                                         │
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   User Query    │───▶│   QA Pipeline    │◀───│   BM25 Retriever│
│                 │    │   (Haystack)     │    │                 │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                                │
                       ┌──────────────────┐
                       │   BERT Reader    │
                       │ (Answer Extract) │
                       └──────────────────┘
```