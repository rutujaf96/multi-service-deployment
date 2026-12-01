import os
import json

def get_microservices():
    services_dir = "services"
    if not os.path.exists(services_dir):
        return []
   
    services = [d for d in os.listdir(services_dir) if os.path.isdir(os.path.join(services_dir, d))]
    return sorted(services)

if __name__ == "__main__":
    print(json.dumps(get_microservices()))