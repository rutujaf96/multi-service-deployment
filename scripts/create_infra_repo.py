import os
import sys
import requests
import subprocess

# ==========================================
# CONFIGURATION
# ==========================================
GITLAB_URL = "https://gitlab.com" 
GITLAB_TOKEN = os.environ.get('GITLAB_TOKEN') 
GITLAB_GROUP = "rutujaf96" 

def create_gitlab_repo(repo_name):
    print(f"Creating GitLab repo: {repo_name}...")
    url = f"{GITLAB_URL}/api/v4/projects"
    headers = {"PRIVATE-TOKEN": GITLAB_TOKEN}
    payload = {
        "name": repo_name,
        "visibility": "private",
        "initialize_with_readme": "true"
    }
    
    response = requests.post(url, headers=headers, data=payload)
    if response.status_code == 201:
        print("Repo created successfully!")
        return response.json()['http_url_to_repo']
    elif response.status_code == 400 and "has already been taken" in response.text:
        print("Repo already exists. Proceeding...")
        return f"https://oauth2:{GITLAB_TOKEN}@gitlab.com/{GITLAB_GROUP}/{repo_name}.git"
    else:
        print(f"Error: {response.text}")
        sys.exit(1)

def create_folder_structure(repo_name, tool):
    print(f"Creating empty folder structure for {tool}...")
    
    base_dir = f"temp_{repo_name}"
    if not os.path.exists(base_dir):
        os.makedirs(base_dir)

    # Folders and Files list
    folders = []
    files = []

    if tool == "TERRAFORM":
        folders = [
            "modules",
            "environments",
            "environments/dev",
            "environments/qa",
            "environments/prod",
            "backend"
        ]
        files = [
            "backend/main.tf",
            "backend/variables.tf",
            "main.tf",
            "variables.tf",
            "outputs.tf",
            "README.md"
        ]
    elif tool == "ANSIBLE":
        folders = [
            "roles",
            "roles/common",
            "roles/common/tasks",
            "roles/common/handlers",
            "roles/common/templates",
            "inventories",
            "inventories/dev",
            "inventories/prod",
            "playbooks"
        ]
        files = [
            "playbooks/site.yml",
            "ansible.cfg",
            "requirements.yml",
            "README.md"
        ]

    # Folders
    for folder in folders:
        folder_path = os.path.join(base_dir, folder)
        os.makedirs(folder_path, exist_ok=True)

    # Empty Files 
    for file in files:
        file_path = os.path.join(base_dir, file)
        if os.path.dirname(file_path):
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
        with open(file_path, 'w') as f:
            f.write("") 

    return base_dir

def push_to_gitlab(repo_url, local_dir, repo_name, tool):
    print(f"Pushing {tool} structure to GitLab...")
    
    # Repo clone 
    subprocess.run(["git", "clone", repo_url], check=True)
    
    # Files copy
    target_dir = repo_name
    subprocess.run(f"cp -r {local_dir}/* {target_dir}/", shell=True, check=True)
    
    # Git commit and push
    os.chdir(target_dir)
    subprocess.run(["git", "config", "user.email", "jenkins@platform.com"], check=True)
    subprocess.run(["git", "config", "user.name", "Jenkins Platform"], check=True)
    subprocess.run(["git", "add", "."], check=True)
    subprocess.run(["git", "commit", "-m", f"Initial {tool} folder structure created by Jenkins"], check=True)
    
    # Push 
    push_url = repo_url.replace("https://", f"https://oauth2:{GITLAB_TOKEN}@")
    subprocess.run(["git", "push", push_url, "main"], check=True)
    
    # Cleanup 
    os.chdir("..")
    subprocess.run(["rm", "-rf", target_dir, local_dir], check=True)
    print(f"Successfully created {tool} repo structure!")

def main():
    if len(sys.argv) < 4:
        print("Usage: python3 create_infra_repo.py <INFRA_TOOL> <REPO_NAME> <MICROSERVICE>")
        sys.exit(1)
        
    tool = sys.argv[1]
    repo_name = sys.argv[2]
    microservice = sys.argv[3]
    
    # 1. Repo 
    repo_url = create_gitlab_repo(repo_name)
    
    # 2. Folder structure 
    local_dir = create_folder_structure(repo_name, tool)
    
    # 3. Push 
    push_to_gitlab(repo_url, local_dir, repo_name, tool)

if __name__ == "__main__":
    main()
