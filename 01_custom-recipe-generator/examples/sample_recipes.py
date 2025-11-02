"""Sample recipes and usage examples for the Custom Recipe Generator."""

import sys
import os

# Add src to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from recipe_generator import RecipeGenerator, RecipeRequest


def example_basic_recipe_generation():
    """Example of basic recipe generation."""
    print("=== Basic Recipe Generation Example ===\n")

    # This would normally use a real AI client
    # For demo purposes, we'll show the structure
    generator = RecipeGenerator(ai_client=None)  # Would pass real client

    # Create a recipe request
    request = RecipeRequest(
        ingredients=["chicken breast", "rice", "broccoli", "garlic", "soy sauce"],
        servings=4,
        difficulty_level="medium",
        cuisine_type="Asian"
    )

    print(f"Ingredients: {', '.join(request.ingredients)}")
    print(f"Servings: {request.servings}")
    print(f"Difficulty: {request.difficulty_level}")
    print(f"Cuisine: {request.cuisine_type}")
    print("\nGenerating recipe... (would call AI API here)")

    # In a real scenario:
    # result = generator.generate_recipe(request)
    # if result["success"]:
    #     recipe = result["recipe"]
    #     print(f"\nRecipe: {recipe['name']}")
    #     print(f"Prep time: {recipe['prep_time']} minutes")
    #     print(f"Cook time: {recipe['cook_time']} minutes")


def example_recipe_with_dietary_restrictions():
    """Example of recipe generation with dietary restrictions."""
    print("\n=== Recipe with Dietary Restrictions Example ===\n")

    request = RecipeRequest(
        ingredients=["tofu", "vegetables", "rice", "ginger", "sesame oil"],
        dietary_restrictions=["vegan", "gluten-free"],
        servings=2,
        difficulty_level="easy",
        cuisine_type="Asian"
    )

    print(f"Ingredients: {', '.join(request.ingredients)}")
    print(f"Dietary restrictions: {', '.join(request.dietary_restrictions)}")
    print(f"Servings: {request.servings}")
    print(f"Difficulty: {request.difficulty_level}")


def example_quick_meal():
    """Example of generating a quick meal recipe."""
    print("\n=== Quick Meal Example (30 minutes) ===\n")

    request = RecipeRequest(
        ingredients=["pasta", "tomatoes", "onion", "garlic", "cheese"],
        servings=2,
        difficulty_level="easy",
        max_cooking_time=30,
        cuisine_type="Italian"
    )

    print(f"Ingredients: {', '.join(request.ingredients)}")
    print(f"Max cooking time: {request.max_cooking_time} minutes")
    print(f"Cuisine: {request.cuisine_type}")


def example_complex_recipe():
    """Example of a more complex recipe generation."""
    print("\n=== Complex Recipe Example ===\n")

    request = RecipeRequest(
        ingredients=[
            "salmon fillets", "quinoa", "asparagus", "lemon",
            "olive oil", "herbs", "white wine"
        ],
        dietary_restrictions=["gluten-free"],
        servings=4,
        difficulty_level="hard",
        cuisine_type="Mediterranean"
    )

    print(f"Ingredients: {', '.join(request.ingredients)}")
    print(f"Dietary restrictions: {', '.join(request.dietary_restrictions)}")
    print(f"Servings: {request.servings}")
    print(f"Difficulty: {request.difficulty_level}")
    print(f"Cuisine: {request.cuisine_type}")


def sample_recipe_output():
    """Example of what a generated recipe might look like."""
    print("\n=== Sample Recipe Output ===\n")

    sample_recipe = {
        "name": "Garlic Butter Chicken with Rice",
        "ingredients": [
            {"quantity": "2", "item": "chicken breasts"},
            {"quantity": "1 cup", "item": "rice"},
            {"quantity": "4 cloves", "item": "garlic, minced"},
            {"quantity": "2 tbsp", "item": "butter"},
            {"quantity": "1", "item": "onion, diced"},
            {"quantity": "2 cups", "item": "chicken broth"},
            {"quantity": "to taste", "item": "salt and pepper"}
        ],
        "instructions": [
            "Season chicken breasts with salt and pepper",
            "Heat butter in a large skillet over medium heat",
            "Add minced garlic and diced onion, sauté for 2-3 minutes",
            "Add chicken breasts and cook for 6-7 minutes per side until golden",
            "Remove chicken and set aside",
            "Add rice to the skillet and toast for 1 minute",
            "Pour in chicken broth and bring to a boil",
            "Return chicken to skillet, reduce heat, and simmer covered for 18-20 minutes",
            "Let rest for 5 minutes before serving"
        ],
        "prep_time": 10,
        "cook_time": 25,
        "servings": 4,
        "difficulty": "medium",
        "cuisine_type": "American",
        "dietary_info": [],
        "nutritional_notes": "High in protein, can be made dairy-free by substituting butter with olive oil"
    }

    print(f"Recipe Name: {sample_recipe['name']}")
    print(f"Prep Time: {sample_recipe['prep_time']} minutes")
    print(f"Cook Time: {sample_recipe['cook_time']} minutes")
    print(f"Total Time: {sample_recipe['prep_time'] + sample_recipe['cook_time']} minutes")
    print(f"Servings: {sample_recipe['servings']}")
    print(f"Difficulty: {sample_recipe['difficulty']}")
    print(f"Cuisine: {sample_recipe['cuisine_type']}")

    print("\nIngredients:")
    for ingredient in sample_recipe['ingredients']:
        qty = ingredient['quantity']
        item = ingredient['item']
        print(f"  - {qty} {item}")

    print("\nInstructions:")
    for i, instruction in enumerate(sample_recipe['instructions'], 1):
        print(f"  {i}. {instruction}")

    if sample_recipe['nutritional_notes']:
        print(f"\nNutritional Notes: {sample_recipe['nutritional_notes']}")


def main():
    """Run all examples."""
    print("Custom Recipe Generator - Usage Examples")
    print("=" * 50)

    example_basic_recipe_generation()
    example_recipe_with_dietary_restrictions()
    example_quick_meal()
    example_complex_recipe()
    sample_recipe_output()

    print("\n" + "=" * 50)
    print("To use the actual recipe generator:")
    print("1. Set up your AI API client (OpenAI, Azure, etc.)")
    print("2. Initialize RecipeGenerator with the client")
    print("3. Create a RecipeRequest with your ingredients")
    print("4. Call generate_recipe() and enjoy your custom recipe!")


if __name__ == "__main__":
    main()