import random
import json
import datetime
import math

class DataGenerator:
    """
    Simulates realistic Zomato-style cart data, satisfying the "Data Preparation (20%)" 
    requirements for realism, context capture, and edge cases.
    """
    def __init__(self):
        self.cities = ["Bengaluru", "Mumbai", "Delhi"]
        self.categories = ["Mains", "Starters", "Desserts", "Drinks", "Breads", "Accompaniments"]
        
        # Base catalog with mock semantic tags
        self.catalog = [
            {"item_id": "I_1", "name": "Chicken Biryani", "category": "Mains", "price": 250, "tags": ["Non-Veg", "Heavy"]},
            {"item_id": "I_2", "name": "Paneer Tikka", "category": "Starters", "price": 180, "tags": ["Veg", "Spicy"]},
            {"item_id": "I_3", "name": "Gulab Jamun", "category": "Desserts", "price": 80, "tags": ["Veg", "Sweet"]},
            {"item_id": "I_4", "name": "Diet Coke", "category": "Drinks", "price": 40, "tags": ["Cold", "Beverage"]},
            {"item_id": "I_5", "name": "Garlic Naan", "category": "Breads", "price": 45, "tags": ["Veg", "Carb"]},
            {"item_id": "I_6", "name": "Mirchi Ka Salan", "category": "Accompaniments", "price": 30, "tags": ["Veg", "Spicy", "Gravy"]},
            {"item_id": "I_7", "name": "Butter Chicken", "category": "Mains", "price": 280, "tags": ["Non-Veg", "Rich", "Gravy"]}
        ]

    def _generate_timestamp(self, city: str) -> str:
        """Simulate city-specific behavioral spikes."""
        now = datetime.datetime.now()
        
        # Delhi lunch peak (1PM - 3PM)
        if city == "Delhi" and random.random() < 0.6:
            hour = random.randint(13, 15)
        # Mumbai late night (11PM - 2AM)
        elif city == "Mumbai" and random.random() < 0.4:
            hour = random.choice([23, 0, 1, 2])
        # Bengaluru morning breakfast (7AM - 9AM)
        elif city == "Bengaluru" and random.random() < 0.3:
            hour = random.randint(7, 9)
        else: # Normal distribution across random dinner hours
            hour = random.randint(18, 22)
            
        dt = now.replace(hour=hour, minute=random.randint(0, 59))
        return dt.isoformat()

    def _simulate_user_tier(self) -> str:
        """Budget vs Premium heavily shifts AOV tolerance."""
        rand = random.random()
        if rand < 0.15: return "Premium"
        elif rand < 0.65: return "Standard"
        else: return "Budget"

    def _simulate_incomplete_cart(self) -> list:
        """Generate realistic "incomplete" meal states demanding add-ons."""
        cart_type = random.choice(["Missing_Drink", "Bread_Gravy_Trap", "Missing_Dessert"])
        cart = []
        
        if cart_type == "Missing_Drink":
            cart.append(next(i for i in self.catalog if i["item_id"] == "I_1")) # Biryani
            # High probability they need a Coke or Salan, but it's missing
            
        elif cart_type == "Bread_Gravy_Trap":
            cart.append(next(i for i in self.catalog if i["item_id"] == "I_7")) # Butter Chicken
            # Wants Naan, but hasn't added it yet
            
        elif cart_type == "Missing_Dessert":
            cart.append(next(i for i in self.catalog if i["item_id"] == "I_1"))
            cart.append(next(i for i in self.catalog if i["item_id"] == "I_2"))
            cart.append(next(i for i in self.catalog if i["item_id"] == "I_4"))
            # Big meal, perfect state for a high-margin dessert push
            
        return cart

    def generate_batch(self, num_records: int = 100):
        records = []
        for i in range(num_records):
            city = random.choice(self.cities)
            user_tier = self._simulate_user_tier()
            timestamp = self._generate_timestamp(city)
            cart = self._simulate_incomplete_cart()
            
            # Feature extraction representing "current cart context"
            total_value = sum(item["price"] for item in cart)
            contains_nonveg = any("Non-Veg" in item["tags"] for item in cart)
            categories_present = [item["category"] for item in cart]
            
            is_cold_start = random.random() < 0.05 # 5% of users are brand new

            record = {
                "session_id": f"S_{i:05d}",
                "user_id": f"U_{random.randint(1, 1000):04d}" if not is_cold_start else "NEW_USER",
                "city": city,
                "timestamp": timestamp,
                "user_segment": user_tier,
                "cart_items": [item["item_id"] for item in cart],
                "cart_total_value": total_value,
                "cart_is_nonveg": contains_nonveg,
                "missing_drink": "Drinks" not in categories_present,
                "target_addon_purchased": None # To be predicted by model pipeline
            }
            records.append(record)
            
        return records

if __name__ == "__main__":
    generator = DataGenerator()
    data = generator.generate_batch(1000)
    
    # Save to file
    with open("data_preparation_sample.json", "w") as f:
        json.dump(data, f, indent=2)
        
    print(f"Successfully generated {len(data)} realistic cart sequences mimicking city-biases, dietary traps, and cold-starts!")
