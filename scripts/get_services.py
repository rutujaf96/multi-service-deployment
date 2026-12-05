import os
import sys

def get_microservices():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    services_dir = os.path.join(base_dir, "services")
    
    if not os.path.exists(services_dir):
        print("ERROR_DIR_NOT_FOUND")
        return

    services = [d for d in os.listdir(services_dir) if os.path.isdir(os.path.join(services_dir, d))]

    print(",".join(sorted(services)))

if __name__ == "__main__":
    get_microservices()
