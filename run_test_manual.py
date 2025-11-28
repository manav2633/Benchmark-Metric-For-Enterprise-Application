import sys
import os
sys.path.append(os.getcwd())

from tests.test_coordinator import test_coordinator_registration
import traceback

try:
    test_coordinator_registration()
    print("Test passed!")
except Exception:
    traceback.print_exc()
