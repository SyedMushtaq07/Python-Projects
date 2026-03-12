import re
import math
from collections import defaultdict, Counter

class SearchEngine:
    def __init__(self):
        self.documents = {}
        self.inverted_index = defaultdict(set)
        self.doc_count = 0
        self.word_freq = defaultdict(lambda: defaultdict(int))
        self.doc_length = {}
    
    def tokenize(self, text):
        """Convert text to lowercase tokens"""
        text = text.lower()
        tokens = re.findall(r'\b\w+\b', text)
        return tokens
    
    def add_document(self, doc_id, content, title=""):
        """Add document to search engine"""
        self.documents[doc_id] = {"title": title, "content": content}
        tokens = self.tokenize(content + " " + title)
        self.doc_length[doc_id] = len(tokens)
        
        for token in tokens:
            self.inverted_index[token].add(doc_id)
            self.word_freq[doc_id][token] += 1
        
        self.doc_count += 1
    
    def remove_document(self, doc_id):
        """Remove document from index"""
        if doc_id not in self.documents:
            return False
        
        content = self.documents[doc_id]["content"]
        title = self.documents[doc_id]["title"]
        tokens = self.tokenize(content + " " + title)
        
        for token in set(tokens):
            self.inverted_index[token].discard(doc_id)
            if not self.inverted_index[token]:
                del self.inverted_index[token]
        
        del self.documents[doc_id]
        del self.word_freq[doc_id]
        del self.doc_length[doc_id]
        self.doc_count -= 1
        return True
    
    def tf(self, term, doc_id):
        """Calculate term frequency"""
        if doc_id not in self.word_freq or term not in self.word_freq[doc_id]:
            return 0
        return self.word_freq[doc_id][term] / self.doc_length[doc_id]
    
    def idf(self, term):
        """Calculate inverse document frequency"""
        doc_freq = len(self.inverted_index.get(term, set()))
        if doc_freq == 0:
            return 0
        return math.log(self.doc_count / doc_freq)
    
    def tf_idf(self, term, doc_id):
        """Calculate TF-IDF score"""
        return self.tf(term, doc_id) * self.idf(term)
    
    def search_boolean(self, query):
        """Boolean search (AND operation)"""
        tokens = self.tokenize(query)
        if not tokens:
            return []
        
        result_docs = self.inverted_index.get(tokens[0], set()).copy()
        for token in tokens[1:]:
            result_docs &= self.inverted_index.get(token, set())
        
        return list(result_docs)
    
    def search_ranked(self, query, top_k=10):
        """Ranked search using TF-IDF"""
        tokens = self.tokenize(query)
        scores = defaultdict(float)
        
        for token in tokens:
            for doc_id in self.inverted_index.get(token, set()):
                scores[doc_id] += self.tf_idf(token, doc_id)
        
        ranked = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        return [(doc_id, score) for doc_id, score in ranked[:top_k]]
    
    def search_phrase(self, phrase):
        """Exact phrase search"""
        tokens = self.tokenize(phrase)
        if not tokens:
            return []
        
        candidate_docs = self.inverted_index.get(tokens[0], set())
        results = []
        
        for doc_id in candidate_docs:
            content = self.documents[doc_id]["content"].lower()
            title = self.documents[doc_id]["title"].lower()
            full_text = title + " " + content
            
            if phrase.lower() in full_text:
                results.append(doc_id)
        
        return results
    
    def search_fuzzy(self, query, max_distance=2):
        """Fuzzy search with edit distance"""
        def edit_distance(s1, s2):
            if len(s1) > len(s2):
                s1, s2 = s2, s1
            distances = range(len(s1) + 1)
            for i2, c2 in enumerate(s2):
                new_distances = [i2 + 1]
                for i1, c1 in enumerate(s1):
                    if c1 == c2:
                        new_distances.append(distances[i1])
                    else:
                        new_distances.append(1 + min(distances[i1], distances[i1 + 1], new_distances[-1]))
                distances = new_distances
            return distances[-1]
        
        tokens = self.tokenize(query)
        matching_docs = set()
        
        for token in tokens:
            for indexed_term in self.inverted_index.keys():
                if edit_distance(token, indexed_term) <= max_distance:
                    matching_docs.update(self.inverted_index[indexed_term])
        
        return list(matching_docs)
    
    def get_document(self, doc_id):
        """Retrieve document by ID"""
        return self.documents.get(doc_id)
    
    def get_stats(self):
        """Get search engine statistics"""
        return {
            "total_documents": self.doc_count,
            "total_terms": len(self.inverted_index),
            "avg_doc_length": sum(self.doc_length.values()) / self.doc_count if self.doc_count > 0 else 0
        }

def load_sample_data(engine):
    """Load sample documents"""
    docs = [
        ("doc1", "Python programming language", "Python is a high-level programming language known for simplicity and readability."),
        ("doc2", "Java programming", "Java is an object-oriented programming language used for enterprise applications."),
        ("doc3", "Web development", "Web development involves creating websites using HTML, CSS, and JavaScript."),
        ("doc4", "Machine learning basics", "Machine learning is a subset of artificial intelligence that learns from data."),
        ("doc5", "Data structures", "Data structures organize and store data efficiently for various operations."),
        ("doc6", "Python for data science", "Python is widely used in data science for analysis and machine learning."),
        ("doc7", "JavaScript frameworks", "JavaScript frameworks like React and Vue simplify web development."),
        ("doc8", "Database systems", "Database systems store and manage structured data for applications."),
    ]
    
    for doc_id, title, content in docs:
        engine.add_document(doc_id, content, title)

def demo():
    print("="*60)
    print("MINI SEARCH ENGINE DEMO")
    print("="*60 + "\n")
    
    engine = SearchEngine()
    load_sample_data(engine)
    
    stats = engine.get_stats()
    print(f"Loaded {stats['total_documents']} documents")
    print(f"Indexed {stats['total_terms']} unique terms\n")
    
    queries = [
        ("python", "ranked"),
        ("programming language", "boolean"),
        ("machine learning", "phrase"),
        ("javascrpt", "fuzzy"),
    ]
    
    for query, search_type in queries:
        print(f"Query: '{query}' (Type: {search_type})")
        print("-" * 60)
        
        if search_type == "ranked":
            results = engine.search_ranked(query, top_k=3)
            for doc_id, score in results:
                doc = engine.get_document(doc_id)
                print(f"  [{doc_id}] {doc['title']} (Score: {score:.4f})")
        
        elif search_type == "boolean":
            results = engine.search_boolean(query)
            for doc_id in results:
                doc = engine.get_document(doc_id)
                print(f"  [{doc_id}] {doc['title']}")
        
        elif search_type == "phrase":
            results = engine.search_phrase(query)
            for doc_id in results:
                doc = engine.get_document(doc_id)
                print(f"  [{doc_id}] {doc['title']}")
        
        elif search_type == "fuzzy":
            results = engine.search_fuzzy(query)
            for doc_id in results:
                doc = engine.get_document(doc_id)
                print(f"  [{doc_id}] {doc['title']}")
        
        if not results:
            print("  No results found")
        print()
    
    print("="*60)

def interactive():
    print("\n" + "="*60)
    print("INTERACTIVE SEARCH ENGINE")
    print("="*60)
    print("\nCommands:")
    print("  add <id> <title> | <content>  - Add document")
    print("  remove <id>                    - Remove document")
    print("  search <query>                 - Ranked search")
    print("  boolean <query>                - Boolean search")
    print("  phrase <query>                 - Phrase search")
    print("  fuzzy <query>                  - Fuzzy search")
    print("  show <id>                      - Show document")
    print("  stats                          - Show statistics")
    print("  list                           - List all documents")
    print("  demo                           - Run demo")
    print("  exit                           - Quit")
    print("\n" + "="*60 + "\n")
    
    engine = SearchEngine()
    load_sample_data(engine)
    print("✓ Loaded 8 sample documents\n")
    
    while True:
        try:
            user_input = input(">>> ").strip()
            if not user_input:
                continue
            
            parts = user_input.split(None, 1)
            cmd = parts[0]
            args = parts[1] if len(parts) > 1 else ""
            
            if cmd == "exit":
                break
            
            elif cmd == "add" and args:
                if "|" in args:
                    id_title, content = args.split("|", 1)
                    parts = id_title.strip().split(None, 1)
                    doc_id = parts[0]
                    title = parts[1] if len(parts) > 1 else ""
                    engine.add_document(doc_id, content.strip(), title)
                    print(f"✓ Added document '{doc_id}'")
                else:
                    print("Format: add <id> <title> | <content>")
            
            elif cmd == "remove" and args:
                if engine.remove_document(args):
                    print(f"✓ Removed document '{args}'")
                else:
                    print(f"Document '{args}' not found")
            
            elif cmd == "search" and args:
                results = engine.search_ranked(args, top_k=5)
                print(f"\nResults for '{args}':")
                for doc_id, score in results:
                    doc = engine.get_document(doc_id)
                    print(f"  [{doc_id}] {doc['title']} (Score: {score:.4f})")
                if not results:
                    print("  No results found")
            
            elif cmd == "boolean" and args:
                results = engine.search_boolean(args)
                print(f"\nBoolean results for '{args}':")
                for doc_id in results:
                    doc = engine.get_document(doc_id)
                    print(f"  [{doc_id}] {doc['title']}")
                if not results:
                    print("  No results found")
            
            elif cmd == "phrase" and args:
                results = engine.search_phrase(args)
                print(f"\nPhrase results for '{args}':")
                for doc_id in results:
                    doc = engine.get_document(doc_id)
                    print(f"  [{doc_id}] {doc['title']}")
                if not results:
                    print("  No results found")
            
            elif cmd == "fuzzy" and args:
                results = engine.search_fuzzy(args)
                print(f"\nFuzzy results for '{args}':")
                for doc_id in results:
                    doc = engine.get_document(doc_id)
                    print(f"  [{doc_id}] {doc['title']}")
                if not results:
                    print("  No results found")
            
            elif cmd == "show" and args:
                doc = engine.get_document(args)
                if doc:
                    print(f"\nDocument: {args}")
                    print(f"Title: {doc['title']}")
                    print(f"Content: {doc['content']}")
                else:
                    print(f"Document '{args}' not found")
            
            elif cmd == "stats":
                stats = engine.get_stats()
                print(f"\nStatistics:")
                print(f"  Total documents: {stats['total_documents']}")
                print(f"  Unique terms: {stats['total_terms']}")
                print(f"  Avg doc length: {stats['avg_doc_length']:.2f}")
            
            elif cmd == "list":
                print("\nAll documents:")
                for doc_id in sorted(engine.documents.keys()):
                    doc = engine.get_document(doc_id)
                    print(f"  [{doc_id}] {doc['title']}")
            
            elif cmd == "demo":
                demo()
            
            else:
                print("Invalid command")
        
        except (KeyboardInterrupt, EOFError):
            break
        except Exception as e:
            print(f"Error: {e}")
    
    print("\nGoodbye!")

if __name__ == "__main__":
    print("\nMini Search Engine")
    print("1. Demo")
    print("2. Interactive")
    print("3. Exit")
    
    while True:
        try:
            choice = input("\nChoice (1-3): ").strip()
            
            if choice == "1":
                demo()
            elif choice == "2":
                interactive()
            elif choice == "3":
                print("\nGoodbye!")
                break
            else:
                print("Invalid choice")
        
        except (KeyboardInterrupt, EOFError):
            print("\nGoodbye!")
            break
