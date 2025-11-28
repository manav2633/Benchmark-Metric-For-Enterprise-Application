from src.agent import BaseAgent
from src.adapters.custom_adapter import CustomAdapter
import inspect

print("BaseAgent abstract methods:", getattr(BaseAgent, "__abstractmethods__", "None"))
print("CustomAdapter abstract methods:", getattr(CustomAdapter, "__abstractmethods__", "None"))

try:
    c = CustomAdapter("n", "r", "g", [])
    print("Success")
except Exception as e:
    print(f"Error: {e}")
