import requests

def get_weather():
    try:
        response = requests.get("https://wttr.in/?format=j1")
        data = response.json()
        condition = data["current_condition"][0]["weatherDesc"][0]["value"]

        if "rain" in condition.lower():
            return "rainy"
        elif "sun" in condition.lower() or "clear" in condition.lower():
            return "sunny"
        else:
            return "cloudy"
    except:
        return "unknown"


def generate_plan(energy, mood, weather):
    if energy == "low":
        tasks = ["Clean a small area", "Reply to messages"]
        if weather == "rainy":
            tasks.append("Watch something relaxing")
        start = "Pick up 5 items in your room"

    elif energy == "medium":
        tasks = ["Do laundry", "Organize your space"]
        start = "Start by sorting clothes"

    else:
        tasks = ["Deep clean", "Run errands"]
        start = "Choose one area and begin"

    return tasks, start


print("\n🌤️ Day Off Planner\n")

energy = input("Energy level (low/medium/high): ").lower()
mood = input("Mood (tired/focused/unmotivated/good): ").lower()

weather = get_weather()
print(f"\nDetected weather: {weather}\n")

tasks, start = generate_plan(energy, mood, weather)

print("Your plan for today:")
for t in tasks:
    print("-", t)

print("Start with:", start)