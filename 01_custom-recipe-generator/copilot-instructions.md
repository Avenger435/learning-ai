# Copilot Instructions for Custom Recipe Generator

## Project Overview
This is an AI-powered Custom Recipe Generator that creates unique, personalized recipes based on available ingredients. The project leverages AI models to generate creative culinary recipes with proper formatting and structure.

## Project Architecture

### Core Components
- **Recipe Generator**: Main module that orchestrates AI-powered recipe generation
- **Ingredient Parser**: Processes and validates user-provided ingredients
- **Prompt Engineering**: Crafts effective prompts for AI recipe generation
- **Response Formatter**: Structures AI responses into readable recipe formats

### Technology Stack
- **Language**: Python 3.8+
- **AI Integration**: OpenAI API / Azure OpenAI / GitHub Models
- **Key Libraries**: 
  - `openai` or `azure-ai-inference` for AI interactions
  - `python-dotenv` for environment management
  - Standard library for string formatting and data handling

## Coding Standards

### Python Style Guide
- Follow PEP 8 conventions
- Use type hints for function parameters and return values
- Prefer f-strings for string formatting over `.format()` or `%` formatting
- Use descriptive variable names (e.g., `available_ingredients`, `dietary_restrictions`)
- Maximum line length: 100 characters
- Use 4 spaces for indentation

### Naming Conventions
- **Functions**: Use snake_case (e.g., `generate_recipe`, `parse_ingredients`)
- **Classes**: Use PascalCase (e.g., `RecipeGenerator`, `IngredientValidator`)
- **Constants**: Use UPPER_SNAKE_CASE (e.g., `MAX_INGREDIENTS`, `DEFAULT_SERVINGS`)
- **Variables**: Use snake_case with descriptive names

### Documentation
- Include docstrings for all functions and classes using Google-style format
- Add inline comments for complex logic
- Maintain a README.md with setup and usage instructions
- Document all environment variables required

## AI Model Integration

### Preferred Approach
- Use environment variables for API keys (never hardcode)
- Implement retry logic for API calls
- Add error handling for rate limits and API failures
- Cache responses when appropriate to reduce API calls

### Prompt Engineering Best Practices
- Use clear, structured prompts with specific instructions
- Include context about ingredients, dietary restrictions, and cuisine preferences
- Request structured output (ingredients list, steps, cooking time, servings)
- Use system messages to set the AI's role as a creative chef
- Leverage f-strings for dynamic prompt construction

### Example Prompt Structure
```python
system_prompt = "You are a creative chef who specializes in creating unique recipes."
user_prompt = f"""Create a recipe using these ingredients: {', '.join(ingredients)}.
Dietary restrictions: {dietary_restrictions}
Cuisine preference: {cuisine_type}
Number of servings: {servings}

Please provide:
1. Recipe name
2. Ingredients list with quantities
3. Step-by-step instructions
4. Estimated cooking time
5. Nutritional information (optional)
"""
```

## Code Organization

### Project Structure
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

### Module Responsibilities
- **recipe_generator.py**: Core logic for generating recipes using AI
- **ingredient_parser.py**: Parse, validate, and normalize ingredient inputs
- **prompt_builder.py**: Build effective AI prompts using f-strings and templates
- **formatters.py**: Format AI responses into readable recipe cards
- **validators.py**: Validate inputs (ingredients, dietary restrictions, servings)

## Variables and Data Handling

### Input Variables
- `ingredients`: List of available ingredients (strings)
- `dietary_restrictions`: List of dietary preferences (vegetarian, vegan, gluten-free, etc.)
- `cuisine_type`: Preferred cuisine style (Italian, Mexican, Asian, etc.)
- `servings`: Number of servings (integer, default: 4)
- `difficulty_level`: Cooking difficulty (easy, medium, hard)
- `cooking_time`: Maximum cooking time in minutes (optional)

### Output Format
Structure recipe responses as dictionaries or dataclasses:
```python
{
    "name": str,
    "ingredients": List[Dict[str, str]],  # [{"item": "flour", "quantity": "2 cups"}]
    "instructions": List[str],
    "prep_time": int,  # minutes
    "cook_time": int,  # minutes
    "servings": int,
    "difficulty": str,
    "cuisine_type": str,
    "dietary_info": List[str]
}
```

## Error Handling

### Required Error Handling
- Validate ingredient list is not empty
- Handle API connection failures gracefully
- Catch and log rate limit errors
- Validate AI responses before returning to user
- Handle malformed AI responses with fallback formatting

### Example Error Handling
```python
try:
    response = client.chat.completions.create(...)
except OpenAIError as e:
    logger.error(f"AI API error: {e}")
    return {"error": "Unable to generate recipe. Please try again."}
except ValueError as e:
    logger.error(f"Invalid input: {e}")
    return {"error": "Please check your ingredients and try again."}
```

## Testing Guidelines

### Unit Tests
- Test ingredient parsing and validation
- Test prompt construction with various inputs
- Mock AI API calls for consistent testing
- Test response formatting and edge cases

### Test Coverage
- Aim for 80%+ code coverage
- Test both happy paths and error scenarios
- Include tests for edge cases (empty inputs, special characters, etc.)

## Environment Configuration

### Required Environment Variables
```
OPENAI_API_KEY=your_api_key_here
MODEL_NAME=gpt-4  # or gpt-3.5-turbo
MAX_TOKENS=1000
TEMPERATURE=0.7
```

### .gitignore Essentials
```
.env
__pycache__/
*.pyc
.pytest_cache/
.venv/
venv/
```

## Best Practices for This Project

1. **Use F-Strings**: Prefer f-strings for all string formatting and prompt construction
2. **Modular Design**: Keep functions small and focused on single responsibilities
3. **Type Safety**: Use type hints throughout the codebase
4. **Configuration**: Use environment variables for all configurable values
5. **Logging**: Implement proper logging for debugging and monitoring
6. **User Experience**: Provide clear error messages and helpful feedback
7. **Creativity**: Encourage diverse and creative recipe generation
8. **Safety**: Validate that generated recipes are safe and reasonable

## AI Prompt Engineering Tips

### Effective Prompts
- Be specific about desired output format
- Provide context about available ingredients
- Include constraints (dietary, time, difficulty)
- Ask for creativity within bounds
- Request practical, achievable recipes

### Prompt Variables to Use
```python
prompt_template = f"""
Generate a {difficulty_level} {cuisine_type} recipe for {servings} people.

Available ingredients: {', '.join(ingredients)}
Dietary restrictions: {', '.join(dietary_restrictions) if dietary_restrictions else 'None'}
Maximum cooking time: {max_time} minutes

Requirements:
- Use only the provided ingredients (you may suggest common pantry staples)
- Follow dietary restrictions strictly
- Include clear, numbered steps
- Provide ingredient quantities
- Estimate prep and cook time
"""
```

## Feature Enhancement Ideas

When extending the project, consider:
- Recipe rating and saving functionality
- Ingredient substitution suggestions
- Nutritional information calculation
- Shopping list generation
- Recipe difficulty analysis
- Cooking timer integration
- Multi-language support
- Recipe variation suggestions

## Performance Considerations

- Cache common ingredient combinations
- Implement request throttling for API calls
- Use async/await for concurrent recipe generation
- Optimize prompt length to reduce token usage
- Consider batch processing for multiple recipes

## Security Notes

- Never commit API keys to version control
- Validate and sanitize all user inputs
- Implement rate limiting for public-facing endpoints
- Use HTTPS for all API communications
- Follow OWASP guidelines for web applications

---

**Remember**: This project is about creativity, user experience, and practical AI application. Focus on generating useful, delicious, and achievable recipes that users will actually want to cook!
