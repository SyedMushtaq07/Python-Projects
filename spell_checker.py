import re
from collections import defaultdict

class SpellChecker:
    def __init__(self):
        self.dictionary = set()
        self.word_freq = defaultdict(int)
        self.alphabet = 'abcdefghijklmnopqrstuvwxyz'
    
    def load_dictionary(self, words):
        """Load words into dictionary"""
        for word in words:
            word_lower = word.lower().strip()
            if word_lower:
                self.dictionary.add(word_lower)
                self.word_freq[word_lower] += 1
    
    def add_word(self, word):
        """Add a word to dictionary"""
        word_lower = word.lower().strip()
        self.dictionary.add(word_lower)
        self.word_freq[word_lower] += 1
    
    def remove_word(self, word):
        """Remove a word from dictionary"""
        word_lower = word.lower().strip()
        self.dictionary.discard(word_lower)
        if word_lower in self.word_freq:
            del self.word_freq[word_lower]
    
    def is_correct(self, word):
        """Check if word is spelled correctly"""
        return word.lower() in self.dictionary
    
    def edit_distance(self, word1, word2):
        """Calculate Levenshtein edit distance"""
        m, n = len(word1), len(word2)
        dp = [[0] * (n + 1) for _ in range(m + 1)]
        
        for i in range(m + 1):
            dp[i][0] = i
        for j in range(n + 1):
            dp[0][j] = j
        
        for i in range(1, m + 1):
            for j in range(1, n + 1):
                if word1[i-1] == word2[j-1]:
                    dp[i][j] = dp[i-1][j-1]
                else:
                    dp[i][j] = 1 + min(dp[i-1][j], dp[i][j-1], dp[i-1][j-1])
        
        return dp[m][n]
    
    def generate_edits(self, word):
        """Generate all words one edit away"""
        splits = [(word[:i], word[i:]) for i in range(len(word) + 1)]
        deletes = [L + R[1:] for L, R in splits if R]
        transposes = [L + R[1] + R[0] + R[2:] for L, R in splits if len(R) > 1]
        replaces = [L + c + R[1:] for L, R in splits if R for c in self.alphabet]
        inserts = [L + c + R for L, R in splits for c in self.alphabet]
        return set(deletes + transposes + replaces + inserts)
    
    def known_edits(self, word):
        """Return known words from one edit away"""
        return set(w for w in self.generate_edits(word) if w in self.dictionary)
    
    def known_edits2(self, word):
        """Return known words from two edits away"""
        return set(e2 for e1 in self.generate_edits(word) 
                  for e2 in self.generate_edits(e1) if e2 in self.dictionary)
    
    def suggest(self, word, max_suggestions=5):
        """Suggest corrections for misspelled word"""
        word_lower = word.lower()
        
        if word_lower in self.dictionary:
            return [word_lower]
        
        # Try one edit away
        candidates = self.known_edits(word_lower)
        
        # Try two edits away if no candidates
        if not candidates:
            candidates = self.known_edits2(word_lower)
        
        # If still no candidates, find closest by edit distance
        if not candidates:
            candidates = self._find_closest(word_lower, max_distance=3)
        
        # Sort by frequency and edit distance
        ranked = sorted(candidates, 
                       key=lambda w: (-self.word_freq[w], self.edit_distance(word_lower, w)))
        
        return ranked[:max_suggestions]
    
    def _find_closest(self, word, max_distance=3):
        """Find words within max_distance edits"""
        candidates = []
        for dict_word in self.dictionary:
            distance = self.edit_distance(word, dict_word)
            if distance <= max_distance:
                candidates.append(dict_word)
        return candidates
    
    def autocorrect(self, word):
        """Return best correction for word"""
        suggestions = self.suggest(word, max_suggestions=1)
        return suggestions[0] if suggestions else word
    
    def check_text(self, text):
        """Check entire text and return misspelled words"""
        words = re.findall(r'\b[a-zA-Z]+\b', text)
        misspelled = []
        
        for word in words:
            if not self.is_correct(word):
                misspelled.append(word)
        
        return misspelled
    
    def correct_text(self, text, auto=False):
        """Correct text with suggestions or auto-correction"""
        words = re.findall(r'\b[a-zA-Z]+\b', text)
        corrections = {}
        
        for word in words:
            if not self.is_correct(word):
                if auto:
                    corrections[word] = self.autocorrect(word)
                else:
                    corrections[word] = self.suggest(word)
        
        return corrections
    
    def apply_corrections(self, text, corrections):
        """Apply corrections to text"""
        for wrong, correct in corrections.items():
            text = re.sub(r'\b' + re.escape(wrong) + r'\b', correct, text, flags=re.IGNORECASE)
        return text
    
    def get_stats(self):
        """Get dictionary statistics"""
        return {
            "total_words": len(self.dictionary),
            "most_common": sorted(self.word_freq.items(), 
                                 key=lambda x: x[1], reverse=True)[:10]
        }
    
    def soundex(self, word):
        """Generate Soundex code for phonetic matching"""
        word = word.upper()
        soundex_map = {
            'BFPV': '1', 'CGJKQSXZ': '2', 'DT': '3',
            'L': '4', 'MN': '5', 'R': '6'
        }
        
        code = word[0]
        for char in word[1:]:
            for key, value in soundex_map.items():
                if char in key:
                    if code[-1] != value:
                        code += value
                    break
        
        code = code.replace('0', '')
        code = (code + '000')[:4]
        return code
    
    def phonetic_suggest(self, word, max_suggestions=5):
        """Suggest words based on phonetic similarity"""
        word_soundex = self.soundex(word)
        candidates = []
        
        for dict_word in self.dictionary:
            if self.soundex(dict_word) == word_soundex:
                candidates.append(dict_word)
        
        return sorted(candidates, key=lambda w: -self.word_freq[w])[:max_suggestions]

def load_sample_dictionary():
    """Load sample dictionary"""
    words = [
        "the", "be", "to", "of", "and", "a", "in", "that", "have", "it",
        "for", "not", "on", "with", "he", "as", "you", "do", "at", "this",
        "but", "his", "by", "from", "they", "we", "say", "her", "she", "or",
        "an", "will", "my", "one", "all", "would", "there", "their", "what",
        "so", "up", "out", "if", "about", "who", "get", "which", "go", "me",
        "when", "make", "can", "like", "time", "no", "just", "him", "know",
        "take", "people", "into", "year", "your", "good", "some", "could",
        "them", "see", "other", "than", "then", "now", "look", "only", "come",
        "its", "over", "think", "also", "back", "after", "use", "two", "how",
        "our", "work", "first", "well", "way", "even", "new", "want", "because",
        "any", "these", "give", "day", "most", "us", "python", "programming",
        "computer", "software", "algorithm", "data", "structure", "function",
        "variable", "string", "integer", "boolean", "array", "list", "dictionary",
        "hello", "world", "example", "test", "code", "debug", "error", "warning"
    ]
    return words

def demo():
    print("="*60)
    print("SPELL CHECKER DEMO")
    print("="*60 + "\n")
    
    checker = SpellChecker()
    dictionary = load_sample_dictionary()
    checker.load_dictionary(dictionary)
    
    print(f"Loaded {len(dictionary)} words into dictionary\n")
    
    print("1. Single Word Checking:")
    print("-" * 60)
    test_words = ["hello", "wrld", "pythn", "algoritm", "teh"]
    for word in test_words:
        is_correct = checker.is_correct(word)
        status = "✓" if is_correct else "✗"
        print(f"  {status} '{word}' - ", end="")
        if not is_correct:
            suggestions = checker.suggest(word, max_suggestions=3)
            print(f"Suggestions: {', '.join(suggestions)}")
        else:
            print("Correct")
    print()
    
    print("2. Text Checking:")
    print("-" * 60)
    text = "Ths is a smple txt with som erors in it"
    print(f"  Original: {text}")
    misspelled = checker.check_text(text)
    print(f"  Misspelled: {', '.join(misspelled)}")
    
    corrections = checker.correct_text(text, auto=True)
    corrected_text = checker.apply_corrections(text, corrections)
    print(f"  Corrected: {corrected_text}\n")
    
    print("3. Edit Distance Examples:")
    print("-" * 60)
    pairs = [("hello", "helo"), ("world", "word"), ("python", "pyton")]
    for w1, w2 in pairs:
        distance = checker.edit_distance(w1, w2)
        print(f"  '{w1}' <-> '{w2}': {distance} edits")
    print()
    
    print("4. Phonetic Matching:")
    print("-" * 60)
    phonetic_words = ["there", "their", "code", "coed"]
    for word in phonetic_words:
        soundex = checker.soundex(word)
        print(f"  '{word}' -> {soundex}")
    print()
    
    print("5. Dictionary Statistics:")
    print("-" * 60)
    stats = checker.get_stats()
    print(f"  Total words: {stats['total_words']}")
    print(f"  Most common: {', '.join([w for w, _ in stats['most_common'][:5]])}")
    
    print("\n" + "="*60)

def interactive():
    print("\n" + "="*60)
    print("INTERACTIVE SPELL CHECKER")
    print("="*60)
    print("\nCommands:")
    print("  check <word>              - Check if word is correct")
    print("  suggest <word>            - Get suggestions for word")
    print("  correct <word>            - Auto-correct word")
    print("  text <text>               - Check entire text")
    print("  autofix <text>            - Auto-correct entire text")
    print("  add <word>                - Add word to dictionary")
    print("  remove <word>             - Remove word from dictionary")
    print("  distance <word1> <word2>  - Calculate edit distance")
    print("  soundex <word>            - Get Soundex code")
    print("  phonetic <word>           - Phonetic suggestions")
    print("  stats                     - Dictionary statistics")
    print("  load                      - Load sample dictionary")
    print("  demo                      - Run demo")
    print("  exit                      - Quit")
    print("\n" + "="*60 + "\n")
    
    checker = SpellChecker()
    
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
            
            elif cmd == "load":
                dictionary = load_sample_dictionary()
                checker.load_dictionary(dictionary)
                print(f"✓ Loaded {len(dictionary)} words")
            
            elif cmd == "check" and args:
                is_correct = checker.is_correct(args)
                if is_correct:
                    print(f"✓ '{args}' is spelled correctly")
                else:
                    print(f"✗ '{args}' is misspelled")
            
            elif cmd == "suggest" and args:
                suggestions = checker.suggest(args, max_suggestions=5)
                if suggestions:
                    print(f"Suggestions for '{args}':")
                    for i, word in enumerate(suggestions, 1):
                        print(f"  {i}. {word}")
                else:
                    print(f"No suggestions found for '{args}'")
            
            elif cmd == "correct" and args:
                corrected = checker.autocorrect(args)
                print(f"'{args}' -> '{corrected}'")
            
            elif cmd == "text" and args:
                misspelled = checker.check_text(args)
                if misspelled:
                    print(f"Misspelled words: {', '.join(set(misspelled))}")
                    print("\nSuggestions:")
                    for word in set(misspelled):
                        suggestions = checker.suggest(word, max_suggestions=3)
                        print(f"  {word}: {', '.join(suggestions)}")
                else:
                    print("No misspelled words found")
            
            elif cmd == "autofix" and args:
                corrections = checker.correct_text(args, auto=True)
                corrected_text = checker.apply_corrections(args, corrections)
                print(f"Original:  {args}")
                print(f"Corrected: {corrected_text}")
            
            elif cmd == "add" and args:
                checker.add_word(args)
                print(f"✓ Added '{args}' to dictionary")
            
            elif cmd == "remove" and args:
                checker.remove_word(args)
                print(f"✓ Removed '{args}' from dictionary")
            
            elif cmd == "distance" and args:
                words = args.split()
                if len(words) == 2:
                    distance = checker.edit_distance(words[0], words[1])
                    print(f"Edit distance: {distance}")
                else:
                    print("Provide two words")
            
            elif cmd == "soundex" and args:
                code = checker.soundex(args)
                print(f"Soundex code for '{args}': {code}")
            
            elif cmd == "phonetic" and args:
                suggestions = checker.phonetic_suggest(args, max_suggestions=5)
                if suggestions:
                    print(f"Phonetic matches for '{args}':")
                    for word in suggestions:
                        print(f"  {word}")
                else:
                    print(f"No phonetic matches for '{args}'")
            
            elif cmd == "stats":
                stats = checker.get_stats()
                print(f"\nDictionary Statistics:")
                print(f"  Total words: {stats['total_words']}")
                if stats['most_common']:
                    print(f"  Most common words:")
                    for word, freq in stats['most_common'][:10]:
                        print(f"    {word}: {freq}")
            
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
    print("\nSpell Checker")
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
