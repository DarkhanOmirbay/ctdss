"""Domain vocabulary shared by Perception (to recognise words) and Knowledge (to reason).

Surface words map to concept ids; the knowledge base defines what each concept means.
"""

FOOD_TERMS = {
    # composite dishes
    "burrito": "burrito", "chicken burrito": "burrito", "bean burrito": "burrito",
    "burrito bowl": "burrito_bowl", "rice bowl": "burrito_bowl",
    "salad bowl": "salad", "salad": "salad",
    "taco": "tacos", "quesadilla": "quesadilla", "pizza": "pizza", "sandwich": "sandwich",
    # starches and grains
    "tortilla": "flour_tortilla", "flour tortilla": "flour_tortilla",
    "whole wheat tortilla": "whole_wheat_tortilla",
    "rice": "white_rice", "white rice": "white_rice", "brown rice": "brown_rice",
    "bread": "white_bread", "white bread": "white_bread", "whole grain bread": "whole_grain_bread",
    "pasta": "pasta", "noodle": "pasta", "potato": "potato", "fry": "fries", "fries": "fries",
    "oatmeal": "oatmeal", "cereal": "cereal",
    # proteins
    "chicken": "chicken", "grilled chicken": "chicken", "beef": "beef", "steak": "beef",
    "fish": "fish", "salmon": "fish", "egg": "eggs", "tofu": "tofu",
    # legumes and vegetables
    "bean": "beans", "black bean": "beans", "pinto bean": "beans", "lentil": "lentils",
    "lettuce": "leafy_greens", "greens": "leafy_greens", "spinach": "leafy_greens",
    "vegetable": "vegetables", "veggie": "vegetables", "salsa": "salsa", "tomato": "vegetables",
    "corn": "corn", "corn salsa": "corn",
    # fats and dairy
    "cheese": "cheese", "sour cream": "cheese", "avocado": "avocado", "guacamole": "avocado",
    # drinks and sweets
    "soda": "soda", "coke": "soda", "juice": "juice", "orange juice": "juice", "water": "water",
    "shake": "sweet_shake", "protein shake": "sweet_shake", "smoothie": "sweet_shake",
    "cookie": "sweets", "cake": "sweets", "donut": "sweets", "candy": "sweets", "dessert": "sweets",
}

SYMPTOM_TERMS = {
    "shaky": "shakiness", "shaking": "shakiness", "trembling": "shakiness",
    "sweaty": "sweating", "sweating": "sweating",
    "dizzy": "dizziness", "lightheaded": "dizziness",
    "confused": "confusion",
    "thirsty": "thirst", "very thirsty": "thirst",
    "blurry vision": "blurred_vision", "blurred vision": "blurred_vision",
    "frequent urination": "frequent_urination",
}

ACTIVITY_TERMS = {
    "walk": "walking", "walked": "walking", "walking": "walking",
    "sat": "sedentary", "sitting": "sedentary", "sit": "sedentary", "desk": "sedentary", "couch": "sedentary",
    "gym": "exercise", "run": "exercise", "ran": "exercise", "bike": "exercise", "workout": "exercise",
}

# phrases that signal a barrier to following an action (used when parsing feedback)
BARRIER_PHRASES = {
    "can't walk": "walking", "cannot walk": "walking", "can not walk": "walking",
    "no time to walk": "walking", "don't like walking": "walking", "hate walking": "walking",
    "at work": "context:work", "too busy": "context:busy", "too tired": "context:tired",
}

NEGATORS = {"no", "without", "not", "never", "skip", "skipped", "didn't", "didnt", "dont", "don't"}

# Food-101 labels (image classifier) -> concept ids; unmapped labels stay unknown
FOOD101_TO_CONCEPT = {
    "breakfast_burrito": "burrito", "tacos": "tacos", "nachos": "tacos",
    "chicken_quesadilla": "quesadilla", "fried_rice": "white_rice", "risotto": "white_rice",
    "caesar_salad": "salad", "greek_salad": "salad", "beet_salad": "salad", "caprese_salad": "salad",
    "seaweed_salad": "salad", "pizza": "pizza", "french_fries": "fries", "club_sandwich": "sandwich",
    "grilled_cheese_sandwich": "sandwich", "hamburger": "sandwich", "omelette": "eggs",
    "huevos_rancheros": "eggs", "steak": "beef", "grilled_salmon": "fish", "pancakes": "sweets",
    "waffles": "sweets", "donuts": "sweets", "ice_cream": "sweets", "chocolate_cake": "sweets",
    "spaghetti_bolognese": "pasta", "spaghetti_carbonara": "pasta", "macaroni_and_cheese": "pasta",
    "guacamole": "avocado", "chicken_curry": "chicken", "chicken_wings": "chicken",
}
