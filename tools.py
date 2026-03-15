
def calculate_expression(expression):
    """Calculate the result of a mathematical expression."""
    try:
        save_expression = expression.sub(r'^0-9+\-*/(). ],', '')
        if save_expression == '':
            return None
        return eval(expression)
    except Exception as e:
        return f"Error: {e}"

def get_weather(city):
    """Get the weather for a given city. mocked implementation.""" 
    print("invoking...............get_weather")
    if isinstance(city, dict):
        city = city["city"]
    cities = {
        "india":" 37°C",
        "usa":" 20°C",
        "uk":" 10°C",
        "canada":" 15°C",
        "australia":" 25°C",
        "new zealand":" 22°C",
        "france":" 18°C",
        "germany":" 16°C",
        "italy":" 14°C",
    }
    if city.lower() not in cities:
        return "Unknown city"
    return f"The weather in {city} is {cities[city.lower()]}"


def get_date():
    """Get the current date. mocked implementation."""
    return datetime.now().strftime("%Y-%m-%d")
def get_time():
    """Get the current time"""
    return datetime.now().strftime("%H:%M:%S")
