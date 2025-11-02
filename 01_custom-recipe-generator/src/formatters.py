"""Output formatting utilities for recipes."""

import re
import logging
from typing import Dict, List, Any, Optional

logger = logging.getLogger(__name__)


class RecipeFormatter:
    """Class for formatting AI responses into structured recipe objects."""

    def __init__(self):
        """Initialize the RecipeFormatter."""
        self.required_fields = [
            "name", "ingredients", "instructions",
            "prep_time", "cook_time", "servings", "difficulty"
        ]

    def format_recipe(self, ai_response: str, request: Any) -> Dict[str, Any]:
        """
        Format raw AI response into a structured recipe dictionary.

        Args:
            ai_response: Raw text response from AI
            request: Original recipe request object

        Returns:
            Structured recipe dictionary
        """
        try:
            # Parse the AI response
            parsed_recipe = self._parse_ai_response(ai_response)

            # Validate and clean the parsed data
            validated_recipe = self._validate_and_clean_recipe(parsed_recipe, request)

            logger.info(f"Successfully formatted recipe: {validated_recipe.get('name', 'Unknown')}")
            return validated_recipe

        except Exception as e:
            logger.error(f"Error formatting recipe: {e}")
            return self._create_error_recipe(str(e))

    def _parse_ai_response(self, response: str) -> Dict[str, Any]:
        """
        Parse the AI response text into structured data.

        Args:
            response: Raw AI response text

        Returns:
            Dictionary with parsed recipe components
        """
        recipe_data = {}

        # Extract recipe name - try multiple formats
        name_match = re.search(r'(?:RECIPE NAME|NAME|RECETTE|RECIPE):\s*(.+?)(?:\n|$)', response, re.IGNORECASE)
        if name_match:
            recipe_data["name"] = name_match.group(1).strip()
        else:
            # Fallback: try to find any line that looks like a title
            lines = response.strip().split('\n')
            for line in lines[:5]:  # Check first 5 lines
                line = line.strip()
                if len(line) > 5 and not line.startswith('-') and not ':' in line[-10:]:
                    recipe_data["name"] = line
                    break

        # Extract ingredients - try multiple formats
        ingredients_match = re.search(
            r'(?:INGREDIENTS):\s*\n?(.*?)(?:\n\n|\nINSTRUCTIONS|\nCOOKING|$)',
            response,
            re.IGNORECASE | re.DOTALL
        )
        if ingredients_match:
            ingredients_text = ingredients_match.group(1)
            recipe_data["ingredients"] = self._parse_ingredients(ingredients_text)

        # Extract instructions - try multiple formats
        instructions_match = re.search(
            r'(?:INSTRUCTIONS):\s*\n?(.*?)(?:\n\n[A-Z]|\nCOOKING|\nNUTRITIONAL|\nNAME|\nRECETTE|$)',
            response,
            re.IGNORECASE | re.DOTALL
        )
        if instructions_match:
            instructions_text = instructions_match.group(1)
            recipe_data["instructions"] = self._parse_instructions(instructions_text)
        else:
            # Fallback: look for numbered steps anywhere in the response
            all_steps = re.findall(r'\d+\.\s*([^\n]+)', response)
            if all_steps:
                recipe_data["instructions"] = all_steps

        # Extract cooking info
        cooking_info = self._parse_cooking_info(response)
        recipe_data.update(cooking_info)

        # Extract nutritional notes
        nutrition_match = re.search(
            r'NUTRITIONAL NOTES:\s*(.+?)(?:\n|$)',
            response,
            re.IGNORECASE | re.DOTALL
        )
        if nutrition_match:
            recipe_data["nutritional_notes"] = nutrition_match.group(1).strip()

        return recipe_data

    def _parse_ingredients(self, ingredients_text: str) -> List[Dict[str, str]]:
        """
        Parse ingredients text into structured list.

        Args:
            ingredients_text: Raw ingredients text

        Returns:
            List of ingredient dictionaries
        """
        ingredients = []
        lines = ingredients_text.strip().split('\n')

        for line in lines:
            line = line.strip()
            if not line or not line.startswith('-'):
                continue

            # Remove the leading dash and clean
            ingredient_text = line[1:].strip()

            # Try to separate quantity from ingredient name
            # Common patterns: "2 cups flour", "1 lb chicken", "3 cloves garlic"
            match = re.match(r'^([\d\s\/½¼¾⅓⅔⅛⅜⅝⅞]+(?:cups?|lbs?|oz|cloves?|slices?|pieces?|tbsp|tsp|ml|g|kg)?)\s+(.+)$',
                           ingredient_text, re.IGNORECASE)

            if match:
                quantity = match.group(1).strip()
                item = match.group(2).strip()
            else:
                # If no quantity found, treat whole as item
                quantity = ""
                item = ingredient_text

            ingredients.append({
                "quantity": quantity,
                "item": item
            })

        return ingredients

    def _parse_instructions(self, instructions_text: str) -> List[str]:
        """
        Parse instructions text into numbered steps.

        Args:
            instructions_text: Raw instructions text

        Returns:
            List of instruction strings
        """
        instructions = []
        lines = instructions_text.strip().split('\n')

        for line in lines:
            line = line.strip()
            if not line:
                continue

            # Remove numbering if present (e.g., "1.", "2.", etc.)
            line = re.sub(r'^\d+\.?\s*', '', line)
            if line:  # Only add non-empty instructions
                instructions.append(line)

        return instructions

    def _parse_cooking_info(self, response: str) -> Dict[str, Any]:
        """
        Parse cooking information from the response.

        Args:
            response: Full AI response text

        Returns:
            Dictionary with cooking information
        """
        info = {}

        # Extract prep time
        prep_match = re.search(r'Prep time:\s*(\d+)\s*minutes?', response, re.IGNORECASE)
        if prep_match:
            info["prep_time"] = int(prep_match.group(1))

        # Extract cook time
        cook_match = re.search(r'Cook time:\s*(\d+)\s*minutes?', response, re.IGNORECASE)
        if cook_match:
            info["cook_time"] = int(cook_match.group(1))

        # Extract servings
        servings_match = re.search(r'Servings:\s*(\d+)', response, re.IGNORECASE)
        if servings_match:
            info["servings"] = int(servings_match.group(1))

        # Extract difficulty
        difficulty_match = re.search(r'Difficulty:\s*(easy|medium|hard)', response, re.IGNORECASE)
        if difficulty_match:
            info["difficulty"] = difficulty_match.group(1).lower()

        # Extract cuisine type
        cuisine_match = re.search(r'Cuisine type:\s*(.+?)(?:\n|$)', response, re.IGNORECASE)
        if cuisine_match:
            info["cuisine_type"] = cuisine_match.group(1).strip()

        return info

    def _validate_and_clean_recipe(self, recipe_data: Dict[str, Any], request: Any) -> Dict[str, Any]:
        """
        Validate and clean the parsed recipe data.

        Args:
            recipe_data: Parsed recipe dictionary
            request: Original request object

        Returns:
            Validated and cleaned recipe dictionary
        """
        # Set defaults for missing required fields
        cleaned_recipe = {
            "name": recipe_data.get("name", "Custom Generated Recipe"),
            "ingredients": recipe_data.get("ingredients", []),
            "instructions": recipe_data.get("instructions", []),
            "prep_time": recipe_data.get("prep_time", 15),
            "cook_time": recipe_data.get("cook_time", 30),
            "servings": recipe_data.get("servings", getattr(request, 'servings', 4)),
            "difficulty": recipe_data.get("difficulty", getattr(request, 'difficulty_level', 'medium')),
            "cuisine_type": recipe_data.get("cuisine_type", getattr(request, 'cuisine_type', 'International')),
            "dietary_info": getattr(request, 'dietary_restrictions', []) or [],
            "nutritional_notes": recipe_data.get("nutritional_notes", "")
        }

        # Ensure we have at least basic content
        if not cleaned_recipe["ingredients"]:
            logger.warning("No ingredients found in recipe, adding placeholder")
            cleaned_recipe["ingredients"] = [{"quantity": "", "item": "Ingredients not properly parsed"}]

        if not cleaned_recipe["instructions"]:
            logger.warning("No instructions found in recipe, adding placeholder")
            cleaned_recipe["instructions"] = ["Instructions not properly parsed"]

        return cleaned_recipe

    def _create_error_recipe(self, error_message: str) -> Dict[str, Any]:
        """
        Create a fallback recipe structure for error cases.

        Args:
            error_message: Error message to include

        Returns:
            Basic error recipe structure
        """
        return {
            "name": "Recipe Generation Error",
            "ingredients": [{"quantity": "", "item": "Unable to parse ingredients"}],
            "instructions": [f"Error: {error_message}"],
            "prep_time": 0,
            "cook_time": 0,
            "servings": 1,
            "difficulty": "unknown",
            "cuisine_type": "unknown",
            "dietary_info": [],
            "nutritional_notes": "Error occurred during recipe generation"
        }