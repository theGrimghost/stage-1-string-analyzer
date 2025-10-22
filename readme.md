# String Analyzer API - Stage 1

A RESTful API service that analyzes strings and stores their computed properties.

## Author
Prince Olamide Babalola

## Stack
Python/Flask + SQLAlchemy + PostgreSQL

## Features

- ✅ String analysis (length, palindrome check, character frequency, etc.)
- ✅ SHA-256 hash generation for unique identification
- ✅ Full CRUD operations (Create, Read, Update, Delete)
- ✅ Advanced filtering (by length, palindrome status, word count, character presence)
- ✅ Natural language query support
- ✅ Persistent storage with SQLAlchemy
- ✅ PostgreSQL for production, SQLite for development

## Computed Properties

For each string, the API computes:
- `length`: Number of characters (including spaces)
- `is_palindrome`: Boolean - reads same forwards and backwards (case-insensitive)
- `unique_characters`: Count of distinct characters
- `word_count`: Number of words separated by whitespace
- `sha256_hash`: SHA-256 hash for unique identification
- `character_frequency_map`: Character occurrence counts

## API Endpoints

### 1. Create/Analyze String
```http
POST /strings
Content-Type: application/json

{
  "value": "string to analyze"
}
```

**Response (201 Created):**
```json
{
  "id": "sha256_hash_value",
  "value": "string to analyze",
  "properties": {
    "length": 16,
    "is_palindrome": false,
    "unique_characters": 12,
    "word_count": 3,
    "sha256_hash": "abc123...",
    "character_frequency_map": {
      "s": 2,
      "t": 3,
      ...
    }
  },
  "created_at": "2025-10-21T10:00:00Z"
}
```

**Error Responses:**
- `409 Conflict`: String already exists
- `400 Bad Request`: Missing or invalid value field
- `422 Unprocessable Entity`: Value is not a string

### 2. Get Specific String
```http
GET /strings/{string_value}
```

**Response (200 OK):** Same structure as create response

**Error Response:**
- `404 Not Found`: String does not exist

### 3. List All Strings with Filtering
```http
GET /strings?is_palindrome=true&min_length=5&max_length=20&word_count=2&contains_character=a
```

**Query Parameters:**
- `is_palindrome`: boolean (true/false)
- `min_length`: integer (minimum string length)
- `max_length`: integer (maximum string length)
- `word_count`: integer (exact word count)
- `contains_character`: string (single character to search for)

**Response (200 OK):**
```json
{
  "data": [
    {
      "id": "hash1",
      "value": "string1",
      "properties": { ... },
      "created_at": "2025-10-21T10:00:00Z"
    }
  ],
  "count": 15,
  "filters_applied": {
    "is_palindrome": true,
    "min_length": 5
  }
}
```

### 4. Natural Language Filtering
```http
GET /strings/filter-by-natural-language?query=all%20single%20word%20palindromic%20strings
```

**Supported Queries:**
- "all single word palindromic strings" → `word_count=1, is_palindrome=true`
- "strings longer than 10 characters" → `min_length=11`
- "strings containing the letter z" → `contains_character=z`
- "palindromic strings" → `is_palindrome=true`

**Response (200 OK):**
```json
{
  "data": [ ... ],
  "count": 3,
  "interpreted_query": {
    "original": "all single word palindromic strings",
    "parsed_filters": {
      "word_count": 1,
      "is_palindrome": true
    }
  }
}
```

### 5. Delete String
```http
DELETE /strings/{string_value}
```

**Response (204 No Content):** Empty response body

**Error Response:**
- `404 Not Found`: String does not exist

## Local Setup

### Prerequisites
- Python 3.9 or higher
- pip (Python package manager)

### Installation

1. **Clone the repository:**
```bash
git clone <your-repo-url>
cd stage_1_string_analyzer
```

2. **Create virtual environment:**
```bash
python -m venv venv
```

3. **Activate virtual environment:**

Windows:
```bash
venv\Scripts\activate
```

Mac/Linux:
```bash
source venv/bin/activate
```

4. **Install dependencies:**
```bash
pip install -r requirements.txt
```

5. **Run the application:**
```bash
python app.py
```

6. **Test the API:**

Visit `http://localhost:5000/` in your browser or use curl:
```bash
curl -X POST http://localhost:5000/strings \
  -H "Content-Type: application/json" \
  -d '{"value": "hello world"}'
```

## Environment Variables

- `DATABASE_URL`: PostgreSQL connection string (auto-configured on Railway)
- `PORT`: Port number (default: 5000)

## Database

- **Development:** SQLite (`strings.db`)
- **Production:** PostgreSQL (provided by Railway)

The application automatically switches between SQLite and PostgreSQL based on the `DATABASE_URL` environment variable.

## Deployment

Deployed on Railway: [Your Railway URL will go here]

### Deploy to Railway:

1. Push code to GitHub
2. Connect Railway to your GitHub repo
3. Railway will auto-detect Python and deploy
4. Add PostgreSQL plugin in Railway dashboard
5. Railway will automatically set `DATABASE_URL`

## Project Structure

```
stage_1_string_analyzer/
├── app.py              # Main application
├── test_api.py         # Test suite
├── requirements.txt    # Python dependencies
├── Procfile           # Railway deployment config
├── .gitignore         # Git ignore rules
└── README.md          # This file
```

## Testing

Run the test suite:
```bash
python test_api.py
```

This will test all endpoints and display results.

## Technologies Used

- **Flask** - Web framework
- **SQLAlchemy** - ORM for database operations
- **PostgreSQL** - Production database
- **SQLite** - Development database
- **Gunicorn** - Production WSGI server

## API Response Format

All responses use `Content-Type: application/json`

Successful responses include the requested data.

Error responses include an `error` field with a descriptive message.

## GitHub Repository

Repository: https://github.com/theGrimghost/[your-repo-name]

## License

This project is part of the HNG Internship Stage 1 Backend Challenge.

## Links

- HNG Internship: https://hng.tech/internship
- HNG Premium: https://hng.tech/premium