"""AI prompt construction for recipe generation."""

import logging
from typing import List, Optional, Dict, Any

logger = logging.getLogger(__name__)


class PromptBuilder:
    """Class for building effective AI prompts for recipe generation."""

    def __init__(self):
        """Initialize the PromptBuilder."""
        self.system_prompt = self._get_system_prompt()

    def _get_system_prompt(self) -> str:
        """Get the system prompt for the AI chef."""
        return """You are a creative and experienced chef who specializes in creating unique, delicious recipes.
You have extensive knowledge of cooking techniques, flavor combinations, and ingredient substitutions.
You create practical, achievable recipes that home cooks can successfully prepare."""

    def build_recipe_prompt(self,
                          ingredients: List[str],
                          dietary_restrictions: Optional[List[str]] = None,
                          cuisine_type: Optional[str] = None,
                          servings: int = 4,
                          difficulty_level: str = "medium",
                          max_cooking_time: Optional[int] = None) -> str:
        """
        Build a comprehensive prompt for recipe generation.

        Args:
            ingredients: List of available ingredients
            dietary_restrictions: List of dietary restrictions
            cuisine_type: Preferred cuisine style
            servings: Number of servings
            difficulty_level: Cooking difficulty (easy, medium, hard)
            max_cooking_time: Maximum cooking time in minutes

        Returns:
            Formatted prompt string for AI
        """
        prompt_parts = []

        # Main instruction
        prompt_parts.append(f"Create a {difficulty_level} recipe for {servings} people using these ingredients:")

        # Ingredients list
        ingredients_text = ", ".join(ingredients)
        prompt_parts.append(f"Available ingredients: {ingredients_text}")

        # Dietary restrictions
        if dietary_restrictions:
            restrictions_text = ", ".join(dietary_restrictions)
            prompt_parts.append(f"Dietary restrictions: {restrictions_text}")
        else:
            prompt_parts.append("Dietary restrictions: None")

        # Cuisine preference
        if cuisine_type:
            prompt_parts.append(f"Cuisine style: {cuisine_type}")
        else:
            prompt_parts.append("Cuisine style: Any (be creative!)")

        # Time constraint
        if max_cooking_time:
            prompt_parts.append(f"Maximum total cooking time: {max_cooking_time} minutes")
        else:
            prompt_parts.append("Cooking time: No specific limit")

        # Output requirements - SIMPLIFIED FORMAT
        prompt_parts.append("""
Create a simple recipe using the ingredients provided. Write it in plain English with a title, ingredients list, and step-by-step instructions.

Format:
NAME: Recipe title

INGREDIENTS:
- ingredient 1
- ingredient 2
- etc.

INSTRUCTIONS:
1. First, do this step in detail.
2. Then, do this next step in detail.
3. Continue with all necessary steps until the recipe is complete.
4. Add more steps as needed - don't stop until the recipe is fully explained.

Make sure to include at least 5-6 detailed instruction steps.
""")

        full_prompt = "\n\n".join(prompt_parts)
        logger.info(f"Built recipe prompt with {len(ingredients)} ingredients")
        return full_prompt

    def build_ingredient_substitution_prompt(self,
                                           original_ingredient: str,
                                           available_ingredients: List[str],
                                           dietary_restrictions: Optional[List[str]] = None) -> str:
        """
        Build a prompt for suggesting ingredient substitutions.

        Args:
            original_ingredient: The ingredient to substitute
            available_ingredients: List of available ingredients
            dietary_restrictions: Dietary restrictions to consider

        Returns:
            Prompt for ingredient substitution suggestions
        """
        prompt = f"""I need a substitution for "{original_ingredient}" in a recipe.

Available ingredients: {', '.join(available_ingredients)}
"""

        if dietary_restrictions:
            prompt += f"Dietary restrictions: {', '.join(dietary_restrictions)}\n"

        prompt += """
Please suggest 2-3 good substitution options that would work well in the recipe.
For each suggestion, explain:
1. Why it would work as a substitute
2. Any adjustments needed in quantity or preparation
3. How it might affect the final dish

Format your response as:
SUBSTITUTION 1: [ingredient]
Reasoning: [explanation]
Adjustments: [any changes needed]

SUBSTITUTION 2: [ingredient]
Reasoning: [explanation]
Adjustments: [any changes needed]
"""

        return prompt

    def build_recipe_variation_prompt(self,
                                    original_recipe: str,
                                    variation_type: str,
                                    constraints: Optional[Dict[str, Any]] = None) -> str:
        """
        Build a prompt for creating recipe variations.

        Args:
            original_recipe: The original recipe text
            variation_type: Type of variation (healthier, spicier, vegetarian, etc.)
            constraints: Additional constraints for the variation

        Returns:
            Prompt for recipe variation
        """
        prompt = f"""Take this recipe and create a {variation_type} variation:

{original_recipe}

"""

        if constraints:
            prompt += "Additional constraints:\n"
            for key, value in constraints.items():
                prompt += f"- {key}: {value}\n"

        prompt += """
Create a modified version that maintains the core appeal of the original recipe while making it more {variation_type}.

Provide the variation in the same format as the original recipe, clearly indicating what changes you made and why.
"""

        return prompt