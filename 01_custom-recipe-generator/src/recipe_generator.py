"""Main recipe generation logic for the Custom Recipe Generator."""

import logging
from typing import Dict, List, Optional, Any
from dataclasses import dataclass

try:
    from .ingredient_parser import IngredientParser
    from .prompt_builder import PromptBuilder
    from .formatters import RecipeFormatter
    from .validators import RecipeValidator
    from .ai_client import AIClientFactory, AIClientWrapper
except ImportError:
    # Fallback for direct execution
    from ingredient_parser import IngredientParser
    from prompt_builder import PromptBuilder
    from formatters import RecipeFormatter
    from validators import RecipeValidator
    from ai_client import AIClientFactory, AIClientWrapper

logger = logging.getLogger(__name__)


@dataclass
class RecipeRequest:
    """Data class for recipe generation requests."""
    ingredients: List[str]
    dietary_restrictions: Optional[List[str]] = None
    cuisine_type: Optional[str] = None
    servings: int = 4
    difficulty_level: str = "medium"
    max_cooking_time: Optional[int] = None


@dataclass
class Recipe:
    """Data class for generated recipes."""
    name: str
    ingredients: List[Dict[str, str]]
    instructions: List[str]
    prep_time: int
    cook_time: int
    servings: int
    difficulty: str
    cuisine_type: str
    dietary_info: List[str]


class RecipeGenerator:
    """Main class for generating AI-powered recipes."""

    def __init__(self, ai_client: Any = None, provider: str = "auto"):
        """
        Initialize the RecipeGenerator.

        Args:
            ai_client: AI client for generating recipes (optional, will auto-create if None)
            provider: AI provider to use ('openai', 'azure', 'lmstudio', 'auto')
        """
        if ai_client is None:
            # Auto-create client based on environment
            if provider == "auto":
                detected_provider = AIClientFactory._detect_provider()
            else:
                detected_provider = provider

            raw_client = AIClientFactory.create_client(provider)
            if raw_client:
                ai_client = AIClientWrapper(raw_client, detected_provider)
            else:
                logger.warning("No AI client could be created. Please check your environment configuration.")

        self.ai_client = ai_client
        self.ingredient_parser = IngredientParser()
        self.prompt_builder = PromptBuilder()
        self.formatter = RecipeFormatter()
        self.validator = RecipeValidator()

    def generate_recipe(self, request: RecipeRequest) -> Dict[str, Any]:
        """
        Generate a recipe based on the provided request.

        Args:
            request: RecipeRequest object with generation parameters

        Returns:
            Dictionary containing the generated recipe or error information
        """
        try:
            # Validate input
            validation_result = self.validator.validate_request(request)
            if not validation_result["valid"]:
                return {"error": validation_result["message"]}

            # Parse and normalize ingredients
            parsed_ingredients = self.ingredient_parser.parse_ingredients(request.ingredients)

            # Build AI prompt
            prompt = self.prompt_builder.build_recipe_prompt(
                ingredients=parsed_ingredients,
                dietary_restrictions=request.dietary_restrictions,
                cuisine_type=request.cuisine_type,
                servings=request.servings,
                difficulty_level=request.difficulty_level,
                max_cooking_time=request.max_cooking_time
            )

            # Generate recipe using AI
            ai_response = self._call_ai_api(prompt)
            if "error" in ai_response:
                if ai_response["error"] == "incomplete_response":
                    logger.info("Using fallback recipe due to incomplete AI response")
                    return self._generate_fallback_recipe(request, parsed_ingredients)
                return ai_response

            # Format and validate response
            formatted_recipe = self.formatter.format_recipe(ai_response["content"], request)

            return {"success": True, "recipe": formatted_recipe}

        except Exception as e:
            logger.error(f"Error generating recipe: {e}")
            return {"error": f"Failed to generate recipe: {str(e)}"}

    def _generate_fallback_recipe(self, request: RecipeRequest, parsed_ingredients: List[str]) -> Dict[str, Any]:
        """
        Generate a simple fallback recipe when AI is unavailable or produces incomplete results.

        Args:
            request: Original recipe request
            parsed_ingredients: Parsed ingredient list

        Returns:
            Dictionary with fallback recipe
        """
        logger.info("Generating fallback recipe")

        # Create a simple recipe based on available ingredients
        ingredients_str = " ".join(parsed_ingredients).lower()

        # Basic recipe templates based on ingredients
        if "bread" in ingredients_str and "egg" in ingredients_str:
            recipe = self._create_french_toast_recipe(request)
        elif "chicken" in ingredients_str and "rice" in ingredients_str:
            recipe = self._create_chicken_rice_recipe(request)
        elif "pasta" in ingredients_str and "tomato" in ingredients_str:
            recipe = self._create_pasta_recipe(request)
        elif "flour" in ingredients_str and "egg" in ingredients_str and "milk" in ingredients_str:
            recipe = self._create_pancake_recipe(request)
        else:
            recipe = self._create_basic_stir_fry_recipe(request, parsed_ingredients)

        return {"success": True, "recipe": recipe}

    def _create_french_toast_recipe(self, request: RecipeRequest) -> Dict[str, Any]:
        """Create a French toast recipe."""
        return {
            "name": "Classic French Toast",
            "ingredients": [
                {"quantity": "4 slices", "item": "bread"},
                {"quantity": "2", "item": "eggs"},
                {"quantity": "1/2 cup", "item": "milk"},
                {"quantity": "1 tsp", "item": "vanilla extract"},
                {"quantity": "1 tbsp", "item": "butter"},
                {"quantity": "2 tbsp", "item": "sugar (optional)"}
            ],
            "instructions": [
                "In a shallow bowl, whisk together eggs, milk, vanilla extract, and sugar until well combined.",
                "Heat butter in a large skillet over medium heat.",
                "Dip each slice of bread into the egg mixture, coating both sides evenly.",
                "Place the bread slices in the hot skillet and cook for 2-3 minutes per side until golden brown.",
                "Serve immediately with your favorite toppings like maple syrup, fresh fruit, or powdered sugar."
            ],
            "prep_time": 10,
            "cook_time": 10,
            "servings": request.servings,
            "difficulty": "easy",
            "cuisine_type": request.cuisine_type or "American",
            "nutritional_notes": "A classic breakfast dish that's quick to prepare and loved by all ages."
        }

    def _create_chicken_rice_recipe(self, request: RecipeRequest) -> Dict[str, Any]:
        """Create a chicken and rice recipe."""
        return {
            "name": "Simple Chicken and Rice",
            "ingredients": [
                {"quantity": "2", "item": "chicken breasts, diced"},
                {"quantity": "1 cup", "item": "rice"},
                {"quantity": "2 cups", "item": "chicken broth or water"},
                {"quantity": "1 tbsp", "item": "oil"},
                {"quantity": "Salt and pepper", "item": "to taste"}
            ],
            "instructions": [
                "Heat oil in a large skillet over medium-high heat.",
                "Add diced chicken and season with salt and pepper. Cook for 5-7 minutes until browned.",
                "Add rice and stir to coat with the oil and chicken juices.",
                "Pour in chicken broth or water and bring to a boil.",
                "Reduce heat to low, cover, and simmer for 18-20 minutes until rice is tender and liquid is absorbed.",
                "Fluff with a fork and serve hot."
            ],
            "prep_time": 10,
            "cook_time": 25,
            "servings": request.servings,
            "difficulty": "easy",
            "cuisine_type": request.cuisine_type or "American",
            "nutritional_notes": "A comforting one-pan meal that's perfect for busy weeknights."
        }

    def _create_pasta_recipe(self, request: RecipeRequest) -> Dict[str, Any]:
        """Create a pasta recipe."""
        return {
            "name": "Simple Tomato Pasta",
            "ingredients": [
                {"quantity": "8 oz", "item": "pasta"},
                {"quantity": "2 cups", "item": "diced tomatoes"},
                {"quantity": "2 tbsp", "item": "oil"},
                {"quantity": "2 cloves", "item": "garlic, minced"},
                {"quantity": "Salt and pepper", "item": "to taste"},
                {"quantity": "Fresh basil", "item": "optional"}
            ],
            "instructions": [
                "Cook pasta according to package directions until al dente. Drain and set aside.",
                "While pasta cooks, heat oil in a large skillet over medium heat.",
                "Add minced garlic and cook for 1 minute until fragrant.",
                "Add diced tomatoes and season with salt and pepper. Cook for 5-7 minutes until tomatoes soften.",
                "Add cooked pasta to the skillet and toss to combine.",
                "Cook for 2-3 more minutes to let flavors meld. Garnish with fresh basil if available."
            ],
            "prep_time": 10,
            "cook_time": 15,
            "servings": request.servings,
            "difficulty": "easy",
            "cuisine_type": request.cuisine_type or "Italian",
            "nutritional_notes": "A light and fresh pasta dish that's ready in under 30 minutes."
        }

    def _create_pancake_recipe(self, request: RecipeRequest) -> Dict[str, Any]:
        """Create a pancake recipe."""
        return {
            "name": "Fluffy Pancakes",
            "ingredients": [
                {"quantity": "1 cup", "item": "flour"},
                {"quantity": "2 tbsp", "item": "sugar"},
                {"quantity": "1 tbsp", "item": "baking powder"},
                {"quantity": "1", "item": "egg"},
                {"quantity": "1 cup", "item": "milk"},
                {"quantity": "2 tbsp", "item": "melted butter"},
                {"quantity": "1/2 tsp", "item": "vanilla extract"}
            ],
            "instructions": [
                "In a large bowl, whisk together flour, sugar, and baking powder.",
                "In another bowl, beat the egg, then add milk, melted butter, and vanilla extract.",
                "Pour the wet ingredients into the dry ingredients and stir until just combined. Don't overmix.",
                "Heat a lightly oiled griddle or skillet over medium heat.",
                "Pour 1/4 cup of batter onto the griddle for each pancake.",
                "Cook until bubbles form on the surface and the edges look set, about 2-3 minutes.",
                "Flip and cook for another 1-2 minutes until golden brown. Serve warm with syrup or toppings."
            ],
            "prep_time": 10,
            "cook_time": 15,
            "servings": request.servings,
            "difficulty": "easy",
            "cuisine_type": request.cuisine_type or "American",
            "nutritional_notes": "Light and fluffy pancakes that are perfect for breakfast or brunch."
        }

    def _create_basic_stir_fry_recipe(self, request: RecipeRequest, ingredients: List[str]) -> Dict[str, Any]:
        """Create a basic stir-fry recipe using available ingredients."""
        return {
            "name": "Simple Vegetable Stir-Fry",
            "ingredients": [
                {"quantity": "2 cups", "item": f"mixed {', '.join(ingredients[:3])}"},
                {"quantity": "1 tbsp", "item": "oil"},
                {"quantity": "Salt and pepper", "item": "to taste"}
            ],
            "instructions": [
                "Heat oil in a large skillet or wok over medium-high heat.",
                "Add your vegetables and stir-fry for 3-5 minutes until they start to soften.",
                "Season with salt and pepper to taste.",
                "Continue cooking for another 2-3 minutes until vegetables are tender-crisp.",
                "Remove from heat and serve immediately as a side dish or over rice."
            ],
            "prep_time": 10,
            "cook_time": 8,
            "servings": request.servings,
            "difficulty": "easy",
            "cuisine_type": request.cuisine_type or "Asian",
            "nutritional_notes": "A quick and healthy way to use up your vegetables."
        }

    def _call_ai_api(self, prompt: str) -> Dict[str, Any]:
        """
        Call the AI API to generate recipe content.

        Args:
            prompt: The prompt to send to the AI

        Returns:
            Dictionary with AI response or error
        """
        if not self.ai_client:
            return {"error": "AI client not configured"}

        try:
            # This would be implemented based on the specific AI client
            # (OpenAI, Azure OpenAI, GitHub Models, etc.)
            response = self.ai_client.generate(prompt)

            # Check if response seems incomplete (very short or has incomplete instructions)
            has_step_1 = "1." in response
            has_step_2 = "2." in response
            has_step_3 = "3." in response
            is_very_short = len(response) < 300
            has_incomplete_instructions = has_step_1 and not (has_step_2 and has_step_3)

            if is_very_short or (len(response) > 1000 and has_incomplete_instructions):
                logger.warning("AI response appears incomplete, using fallback recipe")
                return {"error": "incomplete_response"}

            return {"content": response}
        except Exception as e:
            logger.error(f"AI API call failed: {e}")
            return {"error": f"AI service unavailable: {str(e)}"}