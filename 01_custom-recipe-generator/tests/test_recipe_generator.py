"""Tests for the main RecipeGenerator class."""

import unittest
from unittest.mock import Mock, patch
import sys
import os

# Add src to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from recipe_generator import RecipeGenerator, RecipeRequest


class TestRecipeGenerator(unittest.TestCase):
    """Test cases for RecipeGenerator class."""

    def setUp(self):
        """Set up test fixtures."""
        self.mock_ai_client = Mock()
        self.generator = RecipeGenerator(ai_client=self.mock_ai_client)

    def test_initialization(self):
        """Test RecipeGenerator initialization."""
        self.assertIsNotNone(self.generator.ai_client)
        self.assertIsNotNone(self.generator.ingredient_parser)
        self.assertIsNotNone(self.generator.prompt_builder)
        self.assertIsNotNone(self.generator.formatter)
        self.assertIsNotNone(self.generator.validator)

    def test_generate_recipe_success(self):
        """Test successful recipe generation."""
        # Mock AI response
        mock_response = {
            "content": """
RECIPE NAME: Test Chicken Stir Fry

INGREDIENTS:
- 2 chicken breasts
- 1 onion
- 2 garlic cloves

INSTRUCTIONS:
1. Cut chicken into pieces
2. Cook chicken until done
3. Add vegetables and cook

COOKING INFO:
- Prep time: 15 minutes
- Cook time: 20 minutes
- Servings: 4
- Difficulty: medium
- Cuisine type: Asian
"""
        }
        self.mock_ai_client.generate.return_value = mock_response["content"]

        # Create request
        request = RecipeRequest(
            ingredients=["chicken breast", "onion", "garlic"],
            servings=4,
            difficulty_level="medium"
        )

        # Generate recipe
        result = self.generator.generate_recipe(request)

        # Assertions
        self.assertTrue(result["success"])
        self.assertIn("recipe", result)
        self.assertEqual(result["recipe"]["name"], "Test Chicken Stir Fry")
        self.assertEqual(len(result["recipe"]["ingredients"]), 3)
        self.assertEqual(result["recipe"]["servings"], 4)

    def test_generate_recipe_no_ai_client(self):
        """Test recipe generation without AI client."""
        generator = RecipeGenerator()  # No AI client

        request = RecipeRequest(ingredients=["chicken", "rice"])
        result = generator.generate_recipe(request)

        self.assertIn("error", result)
        self.assertIn("AI client not configured", result["error"])

    def test_generate_recipe_empty_ingredients(self):
        """Test recipe generation with empty ingredients."""
        request = RecipeRequest(ingredients=[])
        result = self.generator.generate_recipe(request)

        self.assertIn("error", result)

    def test_generate_recipe_ai_error(self):
        """Test recipe generation with AI API error."""
        self.mock_ai_client.generate.side_effect = Exception("API Error")

        request = RecipeRequest(ingredients=["chicken", "rice"])
        result = self.generator.generate_recipe(request)

        self.assertIn("error", result)
        self.assertIn("AI service unavailable", result["error"])

    @patch('ingredient_parser.logger')
    def test_generate_recipe_logging(self, mock_logger):
        """Test that appropriate logging occurs during recipe generation."""
        mock_response = {"content": "RECIPE NAME: Test Recipe\nINGREDIENTS:\n- 1 chicken\nINSTRUCTIONS:\n1. Cook\nCOOKING INFO:\n- Prep time: 10 minutes\n- Cook time: 20 minutes\n- Servings: 2\n- Difficulty: easy\n- Cuisine type: Test"}
        self.mock_ai_client.generate.return_value = mock_response["content"]

        request = RecipeRequest(ingredients=["chicken"])
        self.generator.generate_recipe(request)

        # Check that logging occurred in ingredient parser
        mock_logger.info.assert_called()


class TestRecipeRequest(unittest.TestCase):
    """Test cases for RecipeRequest dataclass."""

    def test_recipe_request_creation(self):
        """Test RecipeRequest creation with all parameters."""
        request = RecipeRequest(
            ingredients=["chicken", "rice", "vegetables"],
            dietary_restrictions=["vegetarian"],
            cuisine_type="Asian",
            servings=6,
            difficulty_level="hard",
            max_cooking_time=120
        )

        self.assertEqual(request.ingredients, ["chicken", "rice", "vegetables"])
        self.assertEqual(request.dietary_restrictions, ["vegetarian"])
        self.assertEqual(request.cuisine_type, "Asian")
        self.assertEqual(request.servings, 6)
        self.assertEqual(request.difficulty_level, "hard")
        self.assertEqual(request.max_cooking_time, 120)

    def test_recipe_request_defaults(self):
        """Test RecipeRequest with default values."""
        request = RecipeRequest(ingredients=["chicken"])

        self.assertEqual(request.ingredients, ["chicken"])
        self.assertIsNone(request.dietary_restrictions)
        self.assertIsNone(request.cuisine_type)
        self.assertEqual(request.servings, 4)
        self.assertEqual(request.difficulty_level, "medium")
        self.assertIsNone(request.max_cooking_time)


if __name__ == '__main__':
    unittest.main()