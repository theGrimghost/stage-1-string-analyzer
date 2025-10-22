from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import hashlib
import os
import re

# Initialize Flask app
app = Flask(__name__)
CORS(app)

# Database configuration
DATABASE_URL = os.environ.get('DATABASE_URL', 'sqlite:///strings.db')

# Fix for Railway PostgreSQL URL
if DATABASE_URL.startswith('postgres://'):
    DATABASE_URL = DATABASE_URL.replace('postgres://', 'postgresql://', 1)

app.config['SQLALCHEMY_DATABASE_URI'] = DATABASE_URL
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize database
db = SQLAlchemy(app)

# Database Model
class StringAnalysis(db.Model):
    __tablename__ = 'string_analysis'
    
    id = db.Column(db.String(64), primary_key=True)
    value = db.Column(db.Text, nullable=False, unique=True)
    length = db.Column(db.Integer, nullable=False)
    is_palindrome = db.Column(db.Boolean, nullable=False)
    unique_characters = db.Column(db.Integer, nullable=False)
    word_count = db.Column(db.Integer, nullable=False)
    sha256_hash = db.Column(db.String(64), nullable=False)
    character_frequency = db.Column(db.JSON, nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    
    def to_dict(self):
        """Convert database record to dictionary for JSON response"""
        return {
            "id": self.id,
            "value": self.value,
            "properties": {
                "length": self.length,
                "is_palindrome": self.is_palindrome,
                "unique_characters": self.unique_characters,
                "word_count": self.word_count,
                "sha256_hash": self.sha256_hash,
                "character_frequency_map": self.character_frequency
            },
            "created_at": self.created_at.isoformat() + 'Z'
        }

# Helper function to analyze a string
def analyze_string(value):
    """Analyzes a string and returns all computed properties"""
    length = len(value)
    is_palindrome = value.lower() == value.lower()[::-1]
    unique_characters = len(set(value))
    word_count = len(value.split())
    sha256_hash = hashlib.sha256(value.encode('utf-8')).hexdigest()
    
    character_frequency_map = {}
    for char in value:
        character_frequency_map[char] = character_frequency_map.get(char, 0) + 1
    
    return {
        "length": length,
        "is_palindrome": is_palindrome,
        "unique_characters": unique_characters,
        "word_count": word_count,
        "sha256_hash": sha256_hash,
        "character_frequency_map": character_frequency_map
    }

# Helper function to parse natural language queries
def parse_natural_language_query(query):
    """
    Parses natural language queries into filter parameters
    
    Supported queries:
    - "all single word palindromic strings" -> word_count=1, is_palindrome=true
    - "strings longer than X characters" -> min_length=X+1
    - "strings containing the letter X" -> contains_character=X
    - "palindromic strings" -> is_palindrome=true
    """
    query_lower = query.lower()
    filters = {}
    
    # Check for palindrome
    if 'palindrom' in query_lower:
        filters['is_palindrome'] = True
    
    # Check for single word
    if 'single word' in query_lower:
        filters['word_count'] = 1
    
    # Check for "longer than X characters"
    longer_match = re.search(r'longer than (\d+)', query_lower)
    if longer_match:
        filters['min_length'] = int(longer_match.group(1)) + 1
    
    # Check for "containing the letter X"
    letter_match = re.search(r'containing the letter ([a-z])', query_lower)
    if letter_match:
        filters['contains_character'] = letter_match.group(1)
    
    # Check for "strings containing the letter X" (alternative pattern)
    if not letter_match:
        letter_match = re.search(r'letter ([a-z])', query_lower)
        if letter_match:
            filters['contains_character'] = letter_match.group(1)
    
    return filters

# ============================================
# ENDPOINT 1: POST /strings (Create/Analyze)
# ============================================
@app.route('/strings', methods=['POST'])
def create_string():
    """Analyzes a string and stores it in the database"""
    try:
        data = request.get_json()
        
        if not data or 'value' not in data:
            return jsonify({"error": "Missing 'value' field"}), 400
        
        value = data['value']
        
        if not isinstance(value, str):
            return jsonify({"error": "'value' must be a string"}), 422
        
        properties = analyze_string(value)
        
        existing = StringAnalysis.query.filter_by(value=value).first()
        if existing:
            return jsonify({"error": "String already exists"}), 409
        
        new_string = StringAnalysis(
            id=properties['sha256_hash'],
            value=value,
            length=properties['length'],
            is_palindrome=properties['is_palindrome'],
            unique_characters=properties['unique_characters'],
            word_count=properties['word_count'],
            sha256_hash=properties['sha256_hash'],
            character_frequency=properties['character_frequency_map']
        )
        
        db.session.add(new_string)
        db.session.commit()
        
        return jsonify(new_string.to_dict()), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500

# ============================================
# ENDPOINT 2: GET /strings/{string_value}
# ============================================
@app.route('/strings/<path:string_value>', methods=['GET'])
def get_string(string_value):
    """Retrieves a specific string by its value"""
    # Avoid conflict with /strings/filter-by-natural-language
    if string_value == 'filter-by-natural-language':
        return filter_by_natural_language()
    
    string_record = StringAnalysis.query.filter_by(value=string_value).first()
    
    if not string_record:
        return jsonify({"error": "String not found"}), 404
    
    return jsonify(string_record.to_dict()), 200

# ============================================
# ENDPOINT 3: GET /strings (List with Filters)
# ============================================
@app.route('/strings', methods=['GET'])
def list_strings():
    """
    Lists all strings with optional filtering
    
    Query Parameters:
    - is_palindrome: boolean (true/false)
    - min_length: integer
    - max_length: integer
    - word_count: integer
    - contains_character: string (single character)
    """
    try:
        # Start with all strings
        query = StringAnalysis.query
        
        filters_applied = {}
        
        # Filter by palindrome
        is_palindrome = request.args.get('is_palindrome')
        if is_palindrome is not None:
            is_palindrome_bool = is_palindrome.lower() == 'true'
            query = query.filter(StringAnalysis.is_palindrome == is_palindrome_bool)
            filters_applied['is_palindrome'] = is_palindrome_bool
        
        # Filter by min_length
        min_length = request.args.get('min_length')
        if min_length is not None:
            min_length_int = int(min_length)
            query = query.filter(StringAnalysis.length >= min_length_int)
            filters_applied['min_length'] = min_length_int
        
        # Filter by max_length
        max_length = request.args.get('max_length')
        if max_length is not None:
            max_length_int = int(max_length)
            query = query.filter(StringAnalysis.length <= max_length_int)
            filters_applied['max_length'] = max_length_int
        
        # Filter by word_count
        word_count = request.args.get('word_count')
        if word_count is not None:
            word_count_int = int(word_count)
            query = query.filter(StringAnalysis.word_count == word_count_int)
            filters_applied['word_count'] = word_count_int
        
        # Filter by contains_character
        contains_char = request.args.get('contains_character')
        if contains_char is not None:
            # Case-sensitive: filter strings that contain the character
            query = query.filter(StringAnalysis.value.contains(contains_char))
            filters_applied['contains_character'] = contains_char
        
        # Execute query
        results = query.all()
        
        response = {
            "data": [string.to_dict() for string in results],
            "count": len(results)
        }
        
        if filters_applied:
            response['filters_applied'] = filters_applied
        
        return jsonify(response), 200
        
    except ValueError as e:
        return jsonify({"error": "Invalid query parameter value"}), 400
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ============================================
# ENDPOINT 4: Natural Language Filtering
# ============================================
@app.route('/strings/filter-by-natural-language', methods=['GET'])
def filter_by_natural_language():
    """
    Filters strings using natural language queries
    
    Example queries:
    - "all single word palindromic strings"
    - "strings longer than 10 characters"
    - "strings containing the letter z"
    - "palindromic strings"
    """
    try:
        query_text = request.args.get('query', '')
        
        if not query_text:
            return jsonify({"error": "Missing 'query' parameter"}), 400
        
        # Parse the natural language query
        filters = parse_natural_language_query(query_text)
        
        # Start with all strings
        query = StringAnalysis.query
        
        # Apply parsed filters
        if 'is_palindrome' in filters:
            query = query.filter(StringAnalysis.is_palindrome == filters['is_palindrome'])
        
        if 'word_count' in filters:
            query = query.filter(StringAnalysis.word_count == filters['word_count'])
        
        if 'min_length' in filters:
            query = query.filter(StringAnalysis.length >= filters['min_length'])
        
        if 'contains_character' in filters:
            query = query.filter(StringAnalysis.value.contains(filters['contains_character']))
        
        # Execute query
        results = query.all()
        
        response = {
            "data": [string.to_dict() for string in results],
            "count": len(results),
            "interpreted_query": {
                "original": query_text,
                "parsed_filters": filters
            }
        }
        
        return jsonify(response), 200
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ============================================
# ENDPOINT 5: DELETE /strings/{string_value}
# ============================================
@app.route('/strings/<path:string_value>', methods=['DELETE'])
def delete_string(string_value):
    """Deletes a string from the database"""
    try:
        string_record = StringAnalysis.query.filter_by(value=string_value).first()
        
        if not string_record:
            return jsonify({"error": "String not found"}), 404
        
        db.session.delete(string_record)
        db.session.commit()
        
        return '', 204
        
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500

# Home route
@app.route('/', methods=['GET'])
def home():
    return jsonify({
        "message": "String Analyzer API - Stage 1",
        "endpoints": {
            "POST /strings": "Create/analyze a string",
            "GET /strings/{value}": "Get specific string",
            "GET /strings": "List all strings with filters",
            "GET /strings/filter-by-natural-language": "Natural language filtering",
            "DELETE /strings/{value}": "Delete a string"
        }
    }), 200

# Create database tables
with app.app_context():
    db.create_all()

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)