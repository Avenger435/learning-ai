"""Tests for the RecipeValidator class."""

import unittest
import sys
import os

# Add src to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from validators import RecipeValidator


class MockRequest:
    """Mock request object for testing."""
    def __init__(self, **kwargs):
        for key, value in kwargs.items():
            setattr(self, key, value)


class TestRecipeValidator(unittest.TestCase):
    """Test cases for RecipeValidator class."""

    def setUp(self):
        """Set up test fixtures."""
        self.validator = RecipeValidator()

    def test_validate_request_valid(self):
        """Test validation of a valid request."""
        request = MockRequest(
            ingredients=["chicken", "rice", "onion"],
            servings=4,
            difficulty_level="medium",
            dietary_restrictions=["vegetarian"],
            cuisine_type="Asian",
            max_cooking_time=60
        )

        result = self.validator.validate_request(request)
        self.assertTrue(result["valid"])
        self.assertEqual(result["message"], "Request is valid")

    def test_validate_request_empty_ingredients(self):
        """Test validation with empty ingredients."""
        request = MockRequest(ingredients=[])

        result = self.validator.validate_request(request)
        self.assertFalse(result["valid"])
        self.assertIn("At least one ingredient", result["message"])

    def test_validate_request_too_many_ingredients(self):
        """Test validation with too many ingredients."""
        ingredients = [f"ingredient{i}" for i in range(25)]  # More than max
        request = MockRequest(ingredients=ingredients)

        result = self.validator.validate_request(request)
        self.assertFalse(result["valid"])
        self.assertIn("Too many ingredients", result["message"])

    def test_validate_request_invalid_servings(self):
        """Test validation with invalid servings."""
        # Test negative servings
        request = MockRequest(ingredients=["chicken"], servings=-1)
        result = self.validator.validate_request(request)
        self.assertFalse(result["valid"])

        # Test too many servings
        request = MockRequest(ingredients=["chicken"], servings=20)
        result = self.validator.validate_request(request)
        self.assertFalse(result["valid"])

        # Test non-integer servings
        request = MockRequest(ingredients=["chicken"], servings="4")
        result = self.validator.validate_request(request)
        self.assertFalse(result["valid"])

    def test_validate_request_invalid_difficulty(self):
        """Test validation with invalid difficulty level."""
        request = MockRequest(
            ingredients=["chicken"],
            difficulty_level="expert"
        )

        result = self.validator.validate_request(request)
        self.assertFalse(result["valid"])
        self.assertIn("Invalid difficulty level", result["message"])

    def test_validate_request_invalid_dietary_restrictions(self):
        """Test validation with invalid dietary restrictions."""
        request = MockRequest(
            ingredients=["chicken"],
            dietary_restrictions=["invalid_diet"]
        )

        result = self.validator.validate_request(request)
        self.assertFalse(result["valid"])
        self.assertIn("Invalid dietary restrictions", result["message"])

    def test_validate_request_valid_dietary_restrictions(self):
        """Test validation with valid dietary restrictions."""
        request = MockRequest(
            ingredients=["chicken"],
            dietary_restrictions=["vegetarian", "gluten-free"]
        )

        result = self.validator.validate_request(request)
        self.assertTrue(result["valid"])

    def test_validate_request_no_dietary_restrictions(self):
        """Test validation with no dietary restrictions."""
        request = MockRequest(ingredients=["chicken"])

        result = self.validator.validate_request(request)
        self.assertTrue(result["valid"])

    def test_validate_request_invalid_cooking_time(self):
        """Test validation with invalid cooking time."""
        # Test negative time
        request = MockRequest(ingredients=["chicken"], max_cooking_time=-10)
        result = self.validator.validate_request(request)
        self.assertFalse(result["valid"])

        # Test too long time
        request = MockRequest(ingredients=["chicken"], max_cooking_time=1000)
        result = self.validator.validate_request(request)
        self.assertFalse(result["valid"])

        # Test non-integer time
        request = MockRequest(ingredients=["chicken"], max_cooking_time="60")
        result = self.validator.validate_request(request)
        self.assertFalse(result["valid"])

    def test_validate_recipe_output_valid(self):
        """Test validation of valid recipe output."""
        recipe = {
            "name": "Test Recipe",
            "ingredients": [{"quantity": "1 cup", "item": "flour"}],
            "instructions": ["Mix ingredients", "Bake"],
            "prep_time": 15,
            "cook_time": 30,
            "servings": 4
        }

        result = self.validator.validate_recipe_output(recipe)
        self.assertTrue(result["valid"])

    def test_validate_recipe_output_missing_fields(self):
        """Test validation of recipe output with missing fields."""
        recipe = {
            "name": "Test Recipe"
            # Missing required fields
        }

        result = self.validator.validate_recipe_output(recipe)
        self.assertFalse(result["valid"])
        self.assertIn("Missing required fields", result["message"])

    def test_validate_recipe_output_invalid_ingredients(self):
        """Test validation of recipe output with invalid ingredients."""
        recipe = {
            "name": "Test Recipe",
            "ingredients": "not a list",  # Should be list
            "instructions": ["Step 1"],
            "prep_time": 15,
            "cook_time": 30,
            "servings": 4
        }

        result = self.validator.validate_recipe_output(recipe)
        self.assertFalse(result["valid"])
        self.assertIn("Ingredients must be a list", result["message"])

    def test_validate_recipe_output_empty_ingredients(self):
        """Test validation of recipe output with empty ingredients."""
        recipe = {
            "name": "Test Recipe",
            "ingredients": [],
            "instructions": ["Step 1"],
            "prep_time": 15,
            "cook_time": 30,
            "servings": 4
        }

        result = self.validator.validate_recipe_output(recipe)
        self.assertFalse(result["valid"])
        self.assertIn("must have at least one ingredient", result["message"])

    def test_validate_recipe_output_invalid_times(self):
        """Test validation of recipe output with invalid times."""
        recipe = {
            "name": "Test Recipe",
            "ingredients": [{"quantity": "1 cup", "item": "flour"}],
            "instructions": ["Step 1"],
            "prep_time": -5,  # Invalid negative time
            "cook_time": 30,
            "servings": 4
        }

        result = self.validator.validate_recipe_output(recipe)
        self.assertFalse(result["valid"])
        self.assertIn("must be a non-negative integer", result["message"])


if __name__ == '__main__':
    unittest.main()