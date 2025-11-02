# Custom Recipe Generator

An AI-powered tool that generates unique, personalized recipes based on available ingredients. Uses advanced AI prompts and f-string formatting to create creative culinary masterpieces.

## Features

- 🤖 **AI-Powered Generation**: Leverages state-of-the-art AI models to create unique recipes
- 🥘 **Ingredient-Based**: Generate recipes using only the ingredients you have
- 🥗 **Dietary Restrictions**: Support for vegetarian, vegan, gluten-free, and more
- 🌍 **Cuisine Variety**: Generate recipes from different culinary traditions
- ⏱️ **Time Constraints**: Specify maximum cooking times for quick meals
- 📊 **Structured Output**: Well-formatted recipes with ingredients, instructions, and timing
- ✅ **Input Validation**: Comprehensive validation of ingredients and parameters

## Quick Start

### 1. Installation

```bash
# Clone the repository
git clone <repository-url>
cd custom-recipe-generator

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configuration

```bash
# Copy environment template
cp .env.example .env

# Edit .env with your API keys
# Choose your AI provider (OpenAI, Azure OpenAI, or GitHub Models)
```

### 3. Basic Usage

#### Python API
```python
from src.recipe_generator import RecipeGenerator, RecipeRequest

# Initialize with your AI client
generator = RecipeGenerator(ai_client=your_ai_client)

# Create a recipe request
generator = RecipeGenerator(ai_client=your_ai_client)

# Create a recipe request
request = RecipeRequest(
    ingredients=["chicken breast", "rice", "broccoli", "garlic"],
    servings=4,
    difficulty_level="medium",
    cuisine_type="Asian"
)

# Generate recipe
result = generator.generate_recipe(request)
if result["success"]:
    recipe = result["recipe"]
    print(f"Recipe: {recipe['name']}")
    print(f"Ingredients: {len(recipe['ingredients'])}")
    print(f"Cooking time: {recipe['prep_time'] + recipe['cook_time']} minutes")
```

#### Command Line Interface
```bash
# Basic usage
python cli.py "chicken, rice, broccoli" --servings 4 --cuisine asian

# With dietary restrictions
python cli.py "tofu, vegetables" --dietary "vegan,gluten-free" --quick

# Using LM Studio (local)
python cli.py "pasta, tomatoes" --provider lmstudio --cuisine italian
```

#### Web Interface (Gradio)
```bash
# Launch the web UI
python app.py

# Or use the convenience script
python run_web_ui.py
```

Then open your browser to `http://localhost:7860` to access the interactive web interface.

**Features:**
- 🎨 Modern, user-friendly interface with beautiful design
- 📝 Easy ingredient input with comma-separated format
- ⚙️ Interactive controls for all recipe parameters:
  - Servings (1-12)
  - Difficulty level (easy/medium/hard)
  - Cuisine type (16+ options including Any)
  - Dietary restrictions (comma-separated)
  - Maximum cooking time (optional)
  - AI provider selection (auto-detect or manual)
- 📱 Responsive design that works on desktop and mobile
- 🤖 Real-time AI provider selection with configuration hints
- 📋 Formatted recipe output with ingredients, instructions, and nutritional notes
- ⚠️ Clear error messages and configuration help

**Web UI Screenshots:**
- Input form with all recipe parameters
- Generated recipe display with proper formatting
- Configuration error messages with setup instructions

## AI Provider Setup

### OpenAI
```bash
# In .env file
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-4
```

### Azure OpenAI
```bash
# In .env file
AZURE_OPENAI_API_KEY=your_azure_key_here
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_DEPLOYMENT=your-deployment-name
```

### LM Studio (Local LLM)
```bash
# In .env file
LM_STUDIO_BASE_URL=http://localhost:1234/v1
LM_STUDIO_MODEL=your-local-model-name
```
**Setup LM Studio:**
1. Download and install [LM Studio](https://lmstudio.ai/)
2. Download a compatible model (e.g., Llama, Mistral, or Phi models)
3. Start the local server in LM Studio
4. Use the CLI with `--provider lmstudio`

### GitHub Models
```bash
# In .env file
GITHUB_TOKEN=your_github_token_here
GITHUB_MODEL=gpt-4o
```

## Project Structure

```
custom-recipe-generator/
├── src/
│   ├── __init__.py
│   ├── recipe_generator.py    # Main recipe generation logic
│   ├── ingredient_parser.py   # Ingredient processing
│   ├── prompt_builder.py      # AI prompt construction
│   ├── formatters.py          # Output formatting
│   └── validators.py          # Input validation
├── tests/
│   ├── __init__.py
│   ├── test_recipe_generator.py
│   └── test_validators.py
├── examples/
│   └── sample_recipes.py
├── .env.example
├── .gitignore
├── requirements.txt
├── README.md
└── copilot-instructions.md
```

## API Reference

### RecipeRequest

Data class for recipe generation requests.

```python
@dataclass
class RecipeRequest:
    ingredients: List[str]                    # Available ingredients
    dietary_restrictions: Optional[List[str]] # Dietary constraints
    cuisine_type: Optional[str]              # Preferred cuisine
    servings: int = 4                        # Number of servings
    difficulty_level: str = "medium"         # easy/medium/hard
    max_cooking_time: Optional[int] = None   # Max cooking time in minutes
```

### RecipeGenerator

Main class for generating recipes.

```python
class RecipeGenerator:
    def __init__(self, ai_client):           # Initialize with AI client
    def generate_recipe(self, request):      # Generate recipe from request
```

## Examples

### Basic Recipe Generation
```python
request = RecipeRequest(
    ingredients=["chicken", "rice", "vegetables"],
    servings=4
)
```

### With Dietary Restrictions
```python
request = RecipeRequest(
    ingredients=["tofu", "rice", "vegetables"],
    dietary_restrictions=["vegan", "gluten-free"],
    cuisine_type="Asian"
)
```

### Quick Meal (30 minutes)
```python
request = RecipeRequest(
    ingredients=["pasta", "tomatoes", "onion", "garlic", "cheese"],
    max_cooking_time=30,
    difficulty_level="easy"
)
```

### Using LM Studio (Local)
```python
# Set environment variables for LM Studio
os.environ["LM_STUDIO_BASE_URL"] = "http://localhost:1234/v1"
os.environ["LM_STUDIO_MODEL"] = "your-local-model"

generator = RecipeGenerator(provider="lmstudio")
result = generator.generate_recipe(request)
```

## Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src --cov-report=html

# Run specific test file
pytest tests/test_recipe_generator.py
```

## Development

### Code Style
- Follow PEP 8 conventions
- Use type hints for all function parameters
- Maximum line length: 100 characters
- Use f-strings for string formatting

### Adding New Features
1. Create feature branch
2. Add tests for new functionality
3. Implement the feature
4. Update documentation
5. Run full test suite

### Contributing
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## Configuration Options

| Variable | Description | Default |
|----------|-------------|---------|
| `OPENAI_API_KEY` | OpenAI API key | - |
| `AZURE_OPENAI_API_KEY` | Azure OpenAI key | - |
| `GITHUB_TOKEN` | GitHub token for models | - |
| `MAX_TOKENS` | Maximum AI response tokens | 2000 |
| `TEMPERATURE` | AI creativity level (0.0-1.0) | 0.7 |
| `LOG_LEVEL` | Logging level | INFO |

## Troubleshooting

### Common Issues

**Import Errors**
- Ensure you're in the correct directory
- Activate virtual environment
- Install requirements: `pip install -r requirements.txt`

**AI API Errors**
- Check API key configuration in `.env`
- Verify API quotas and limits
- Check network connectivity

**Validation Errors**
- Ensure ingredients list is not empty
- Check dietary restrictions are valid
- Verify servings are between 1-12

### Debug Mode
```bash
# Enable debug logging
export LOG_LEVEL=DEBUG
python your_script.py
```

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgments

- Built with AI assistance for enhanced recipe creativity
- Inspired by the joy of cooking and culinary exploration
- Thanks to the open-source community for amazing AI tools

---

**Happy Cooking! 🍳👨‍🍳**