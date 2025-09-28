
"""
Elasticsearch-Powered Question Answering System using Haystack
Based on: https://medium.com/@technorahmon/building-an-elasticsearch-powered-question-answering-system-setup-and-pipeline-construction-4c158d73e055
Implementation reference: https://github.com/TechnoRahmon/error-plms

This system processes training.xlsx file and creates a QA system using:
- Elasticsearch as document store
- Haystack framework
- BM25 retriever
- BERT-based reader model
"""

import pandas as pd
import requests
from elasticsearch import Elasticsearch
import json
import logging
import warnings

# Suppress warnings
warnings.filterwarnings("ignore")

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class ElasticsearchQASystem:
    """
    A complete Question Answering System using Elasticsearch and Haystack
    """
    
    def __init__(self, host='localhost', index_name='training_qa', excel_file='traning.xlsx'):
        """
        Initialize the QA System
        
        Args:
            host (str): Elasticsearch host
            index_name (str): Elasticsearch index name
            excel_file (str): Path to training Excel file
        """
        self.host = host
        self.index_name = index_name
        self.excel_file = excel_file
        self.doc_store = None
        self.retriever = None
        self.reader = None
        self.qa_pipeline = None
        
    def check_elasticsearch_health(self):
        """Check if Elasticsearch is running and healthy"""
        try:
            response = requests.get(f'http://{self.host}:9200/_cluster/health')
            health = response.json()
            print(f"Elasticsearch Status: {health['status']}")
            print(f"Number of nodes: {health['number_of_nodes']}")
            return health['status'] in ['green', 'yellow']
        except Exception as e:
            print(f"Error connecting to Elasticsearch: {e}")
            print("Please make sure Elasticsearch is running on localhost:9200")
            print("You can start it with: docker run -p 127.0.0.1:9200:9200 -p 127.0.0.1:9300:9300 -e \"discovery.type=single-node\" docker.elastic.co/elasticsearch/elasticsearch:7.17.9")
            return False
    
    def preprocess_excel_data(self):
        """
        Read and preprocess the Excel training data
        
        Returns:
            list: Formatted data for Elasticsearch indexing
        """
        try:
            # Read Excel file
            df = pd.read_excel(self.excel_file)
            print(f"Loaded Excel file with {df.shape[0]} rows and {df.shape[1]} columns")
            print(f"Columns: {df.columns.tolist()}")
            
            # Clean data - remove NaN values and empty rows
            df_clean = df.dropna()
            
            # Create documents from Q&A pairs
            documents = []
            for idx, row in df_clean.iterrows():
                question = str(row['Câu hỏi']).strip()
                answer = str(row['Trả lời']).strip()
                
                # Skip header rows or invalid data
                if question and answer and len(question) > 3 and len(answer) > 3:
                    # Create document with both question and answer for better retrieval
                    content = f"Câu hỏi: {question}\nTrả lời: {answer}"
                    
                    document = {
                        'content': content,
                        'meta': {
                            'source': 'training_data',
                            'question': question,
                            'answer': answer,
                            'row_id': idx
                        }
                    }
                    documents.append(document)
            
            print(f"Created {len(documents)} documents from Excel data")
            return documents
            
        except Exception as e:
            print(f"Error processing Excel file: {e}")
            return []
    
    def setup_elasticsearch_store(self):
        """Initialize Elasticsearch client"""
        try:
            self.doc_store = Elasticsearch([
                f'http://{self.host}:9200'
            ])
            
            # Test connection
            if not self.doc_store.ping():
                print("Cannot ping Elasticsearch")
                return False
                
            # Create index if not exists
            if not self.doc_store.indices.exists(index=self.index_name):
                mapping = {
                    "mappings": {
                        "properties": {
                            "content": {"type": "text", "analyzer": "standard"},
                            "title": {"type": "text"},
                            "meta": {"type": "object"}
                        }
                    }
                }
                self.doc_store.indices.create(index=self.index_name, body=mapping)
                
            logger.info(f"Connected to Elasticsearch with index: {self.index_name}")
            return True
        except Exception as e:
            logger.error(f"Error setting up Elasticsearch: {e}")
            return False
    
    def index_documents(self, documents):
        """
        Upload processed documents to Elasticsearch
        
        Args:
            documents (list): List of document dictionaries
        """
        try:
            if not documents:
                print("No documents to index")
                return False

            # Clear existing documents
            try:
                self.doc_store.indices.delete(index=self.index_name)
                # Recreate index
                mapping = {
                    "mappings": {
                        "properties": {
                            "content": {"type": "text", "analyzer": "standard"},
                            "title": {"type": "text"},
                            "meta": {"type": "object"}
                        }
                    }
                }
                self.doc_store.indices.create(index=self.index_name, body=mapping)
            except:
                pass  # Index might not exist

            # Index documents
            for doc in documents:
                self.doc_store.index(
                    index=self.index_name,
                    id=doc.get('id', doc.get('meta', {}).get('row_id')),
                    body={
                        'content': doc['content'],
                        'title': doc.get('title', ''),
                        'meta': doc.get('meta', {})
                    }
                )
            
            # Refresh index
            self.doc_store.indices.refresh(index=self.index_name)
            
            # Get document count
            result = self.doc_store.count(index=self.index_name)
            doc_count = result['count']
            print(f"Successfully indexed {doc_count} documents")
            return True

        except Exception as e:
            print(f"Error indexing documents: {e}")
            return False

    def setup_qa_pipeline(self):
        """Initialize search functionality"""
        try:
            # Setup is complete - using direct Elasticsearch search
            self.retriever = True  # Flag to indicate system is ready
            print("Direct Elasticsearch search initialized")
            print("Simple QA system ready (retrieval-based)")
            return True
            
        except Exception as e:
            print(f"Error setting up QA pipeline: {e}")
            return False
    
    def extract_answer(self, response_obj):
        """
        Format and display query results
        
        Args:
            response_obj (dict): Response from QA pipeline
        """
        query = response_obj['query']
        answers = response_obj['answers']
        
        if len(answers) > 0:
            print(f'\n🤔 Câu hỏi: {query}')
            print("=" * 50)
            for index, answer in enumerate(answers):
                # Handle both object and dictionary answer formats
                if isinstance(answer, dict):
                    score = answer.get('score', 0.0)
                    answer_text = answer.get('answer', 'No answer')
                else:
                    score = getattr(answer, 'score', 0.0)
                    answer_text = getattr(answer, 'answer', str(answer))
                
                confidence = f"{score:.3f}" if score else "N/A"
                print(f'✅ Câu trả lời {index+1} (Độ tin cậy: {confidence}): {answer_text}')
        else:
            print(f'\n🤔 Câu hỏi: {query}')
            print("❌ Không tìm thấy câu trả lời phù hợp")
    
    def ask(self, query="", top_k=3):
        """
        Query the QA system
        
        Args:
            query (str): Question to ask
            top_k (int): Number of answers to return
        """
        if len(query.strip()) == 0:
            print("⚠️  Vui lòng nhập câu hỏi")
            return
        
        if not self.retriever:
            print("❌ Retriever chưa được khởi tạo")
            return
        
        try:
            # Use direct Elasticsearch search
            search_body = {
                "query": {
                    "multi_match": {
                        "query": query,
                        "fields": ["content^2", "title"],
                        "type": "best_fields",
                        "fuzziness": "AUTO"
                    }
                },
                "size": top_k
            }
            
            search_result = self.doc_store.search(
                index=self.index_name,
                body=search_body
            )
            
            # Create response object in expected format
            response = {
                'query': query,
                'answers': []
            }
            
            # Convert search results to answer format
            for i, hit in enumerate(search_result['hits']['hits']):
                try:
                    content = hit['_source']['content']
                    score = hit['_score']
                    doc_id = hit['_id']
                    
                    # Extract answer from content (try to get the answer part)
                    if 'Câu trả lời:' in content:
                        answer_text = content.split('Câu trả lời:')[1].strip()
                    else:
                        answer_text = content
                    
                    # Truncate if too long
                    if len(answer_text) > 300:
                        answer_text = answer_text[:300] + "..."
                    
                    response['answers'].append({
                        'answer': answer_text,
                        'score': float(score),
                        'document_id': str(doc_id)
                    })
                    
                except Exception as doc_error:
                    logger.error(f"Error processing document {i}: {doc_error}")
                    continue
            
            self.extract_answer(response)
            
        except Exception as e:
            print(f"❌ Lỗi khi xử lý câu hỏi: {e}")
            import traceback
            traceback.print_exc()
    
    def initialize_system(self):
        """
        Complete system initialization pipeline
        
        Returns:
            bool: True if successful, False otherwise
        """
        print("🚀 Đang khởi tạo hệ thống Question Answering...")
        print("=" * 60)
        
        # 1. Check Elasticsearch
        print("1. Kiểm tra kết nối Elasticsearch...")
        if not self.check_elasticsearch_health():
            return False
        
        # 2. Process Excel data
        print("\n2. Xử lý dữ liệu Excel...")
        documents = self.preprocess_excel_data()
        if not documents:
            return False
        
        # 3. Setup document store
        print("\n3. Thiết lập Elasticsearch document store...")
        if not self.setup_elasticsearch_store():
            return False
        
        # 4. Index documents
        print("\n4. Đánh index tài liệu...")
        if not self.index_documents(documents):
            return False
        
        # 5. Setup QA pipeline
        print("\n5. Khởi tạo QA pipeline...")
        if not self.setup_qa_pipeline():
            return False
        
        print("\n✅ Hệ thống đã sẵn sàng!")
        print("=" * 60)
        return True
    
    def run_example_queries(self):
        """Run some example queries to demonstrate the system"""
        print("\n🎯 Thử nghiệm với một số câu hỏi mẫu:")
        print("=" * 60)
        
        example_queries = [
            "The Fucoidan là gì?",
            "Công dụng của The Fucoidan",
            "Sản phẩm có điểm nổi bật gì?",
            "Tên sản phẩm"
        ]
        
        for query in example_queries:
            self.ask(query)
            print()


def main():
    """Main function to run the QA system"""
    
    # Initialize the system
    qa_system = ElasticsearchQASystem()
    
    # Setup and initialize
    if qa_system.initialize_system():
        
        # Run example queries
        qa_system.run_example_queries()
        
        # Interactive mode
        print("\n🎮 Chế độ tương tác - Nhập câu hỏi của bạn:")
        print("Gõ 'quit' để thoát")
        print("-" * 60)
        
        while True:
            try:
                user_query = input("\n❓ Câu hỏi: ").strip()
                
                if user_query.lower() in ['quit', 'exit', 'q', 'thoát']:
                    print("👋 Tạm biệt!")
                    break
                
                if user_query:
                    qa_system.ask(user_query)
                else:
                    print("⚠️  Vui lòng nhập câu hỏi hợp lệ")
                    
            except KeyboardInterrupt:
                print("\n👋 Tạm biệt!")
                break
    else:
        print("❌ Không thể khởi tạo hệ thống. Vui lòng kiểm tra lại các thiết lập.")


if __name__ == "__main__":
    main()