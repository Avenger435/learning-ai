"""Ingredient processing and parsing utilities."""

import re
import logging
from typing import List, Dict, Any

logger = logging.getLogger(__name__)


class IngredientParser:
    """Class for parsing and normalizing ingredient inputs."""

    # Common ingredient variations and normalizations
    INGREDIENT_NORMALIZATIONS = {
        # Proteins
        "chicken breast": ["chicken breasts", "chicken breast meat", "boneless chicken breast"],
        "ground beef": ["ground beef", "hamburger meat", "minced beef"],
        "eggs": ["egg", "eggs"],
        "cheese": ["cheddar", "mozzarella", "parmesan", "feta"],

        # Vegetables
        "onion": ["onions", "yellow onion", "white onion", "red onion"],
        "garlic": ["garlic cloves", "garlic clove", "minced garlic"],
        "tomato": ["tomatoes", "fresh tomatoes", "roma tomatoes"],
        "potato": ["potatoes", "russet potatoes", "red potatoes"],

        # Herbs and spices
        "salt": ["sea salt", "kosher salt", "table salt"],
        "pepper": ["black pepper", "ground pepper"],
        "olive oil": ["extra virgin olive oil", "evoo"],

        # Dairy
        "milk": ["whole milk", "2% milk", "skim milk"],
        "butter": ["unsalted butter", "salted butter"],

        # Pantry staples
        "flour": ["all-purpose flour", "ap flour"],
        "sugar": ["white sugar", "granulated sugar"],
        "rice": ["white rice", "brown rice", "jasmine rice"],
    }

    def __init__(self):
        """Initialize the IngredientParser."""
        self.normalized_cache = {}

    def parse_ingredients(self, ingredients: List[str]) -> List[str]:
        """
        Parse and normalize a list of ingredients.

        Args:
            ingredients: List of ingredient strings

        Returns:
            List of normalized ingredient strings
        """
        if not ingredients:
            return []

        normalized = []
        for ingredient in ingredients:
            normalized_ingredient = self._normalize_ingredient(ingredient.strip().lower())
            if normalized_ingredient:
                normalized.append(normalized_ingredient)

        # Remove duplicates while preserving order
        seen = set()
        unique_ingredients = []
        for ingredient in normalized:
            if ingredient not in seen:
                seen.add(ingredient)
                unique_ingredients.append(ingredient)

        logger.info(f"Parsed {len(ingredients)} ingredients into {len(unique_ingredients)} unique items")
        return unique_ingredients

    def _normalize_ingredient(self, ingredient: str) -> str:
        """
        Normalize a single ingredient string.

        Args:
            ingredient: Raw ingredient string

        Returns:
            Normalized ingredient string
        """
        if not ingredient:
            return ""

        # Check cache first
        if ingredient in self.normalized_cache:
            return self.normalized_cache[ingredient]

        # Clean the ingredient
        cleaned = self._clean_ingredient_text(ingredient)

        # Try to find a canonical form
        for canonical, variations in self.INGREDIENT_NORMALIZATIONS.items():
            if cleaned in variations or cleaned == canonical:
                self.normalized_cache[ingredient] = canonical
                return canonical

        # If no canonical form found, use the cleaned version
        self.normalized_cache[ingredient] = cleaned
        return cleaned

    def _clean_ingredient_text(self, text: str) -> str:
        """
        Clean and standardize ingredient text.

        Args:
            text: Raw ingredient text

        Returns:
            Cleaned ingredient text
        """
        # Remove quantities and measurements
        # Common patterns: "2 cups", "1 lb", "3 cloves", etc.
        text = re.sub(r'^\d+\s*(?:cups?|lbs?|oz|cloves?|slices?|pieces?)\s+', '', text)
        text = re.sub(r'^\d+(?:\/\d+)?\s*(?:cups?|lbs?|oz|cloves?|slices?|pieces?)\s+', '', text)

        # Remove common qualifiers
        qualifiers_to_remove = [
            'fresh', 'dried', 'chopped', 'diced', 'minced', 'sliced',
            'grated', 'shredded', 'crushed', 'ground', 'powdered'
        ]

        words = text.split()
        filtered_words = []
        for word in words:
            if word.lower() not in qualifiers_to_remove:
                filtered_words.append(word)

        return ' '.join(filtered_words).strip()

    def categorize_ingredients(self, ingredients: List[str]) -> Dict[str, List[str]]:
        """
        Categorize ingredients by type.

        Args:
            ingredients: List of ingredient strings

        Returns:
            Dictionary with ingredient categories
        """
        categories = {
            "proteins": [],
            "vegetables": [],
            "fruits": [],
            "dairy": [],
            "grains": [],
            "spices": [],
            "pantry": [],
            "other": []
        }

        # Simple categorization logic (can be expanded)
        protein_keywords = ["chicken", "beef", "pork", "fish", "tofu", "eggs", "cheese"]
        vegetable_keywords = ["onion", "garlic", "tomato", "potato", "carrot", "lettuce", "spinach"]
        fruit_keywords = ["apple", "banana", "orange", "lemon", "lime", "berries"]
        dairy_keywords = ["milk", "cheese", "butter", "yogurt", "cream"]
        grain_keywords = ["rice", "pasta", "bread", "flour", "oats"]
        spice_keywords = ["salt", "pepper", "cumin", "paprika", "thyme", "basil"]

        for ingredient in ingredients:
            ingredient_lower = ingredient.lower()

            if any(keyword in ingredient_lower for keyword in protein_keywords):
                categories["proteins"].append(ingredient)
            elif any(keyword in ingredient_lower for keyword in vegetable_keywords):
                categories["vegetables"].append(ingredient)
            elif any(keyword in ingredient_lower for keyword in fruit_keywords):
                categories["fruits"].append(ingredient)
            elif any(keyword in ingredient_lower for keyword in dairy_keywords):
                categories["dairy"].append(ingredient)
            elif any(keyword in ingredient_lower for keyword in grain_keywords):
                categories["grains"].append(ingredient)
            elif any(keyword in ingredient_lower for keyword in spice_keywords):
                categories["spices"].append(ingredient)
            else:
                categories["pantry"].append(ingredient)

        return categories