import os
import sys
import requests
import subprocess
import json

# ==========================================
# CONFIGURATION
# ==========================================
GITLAB_URL = "https://gitlab.com" # If you use self-hosted tar its your GitLab URL
GITLAB_TOKEN = os.environ.get('GITLAB_TOKEN') # Jenkins madhun env var madhe ghyaycha
GITLAB_GROUP = "rutujaf96" # Your GitLab username or group name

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
    
    # Folder Structure define 
    # Only create folders and empty files 
    if tool == "TERRAFORM":
        structure = {
            "modules": [],
            "environments": [],
            "environments/dev": [],
            "environments/qa": [],
            "environments/prod": [],
            "backend": [],
            "backend/main.tf": "",
            "backend/variables.tf": "",
            "main.tf": "",
            "variables.tf": "",
            "outputs.tf": "",
            "README.md": f"# Terraform Repo for {repo_name}\n"
        }
    elif tool == "ANSIBLE":
        structure = {
            "roles": [],
            "roles/common": [],
            "roles/common/tasks": [],
            "roles/common/handlers": [],
            "roles/common/templates": [],
            "inventories": [],
            "inventories/dev": [],
            "inventories/prod": [],
            "playbooks": [],
            "playbooks/site.yml": "",
            "ansible.cfg": "",
            "requirements.yml": "",
            "README.md": f"# Ansible Repo for {repo_name}\n"
        }
    
    # create files in Temp folder.
    base_dir = f"temp_{repo_name}"
    if not os.path.exists(base_dir):
        os.makedirs(base_dir)
        
    for path, content in structure.items():
        full_path = os.path.join(base_dir, path)
        if path.endswith('.tf') or path.endswith('.yml') or path.endswith('.cfg') or path.endswith('.md'):
            # This is a file, not folder
            os.makedirs(os.path.dirname(full_path), exist_ok=True) if os.path.dirname(full_path) else None
            with open(full_path, 'w') as f:
                f.write(content)
        else:
            # This is folder
            os.makedirs(full_path, exist_ok=True)
            
    return base_dir

def push_to_gitlab(repo_url, local_dir, repo_name, tool):
    print(f"Pushing {tool} structure to GitLab...")
    
    # Repo clone kara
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
    
    # Push kara (token in URL)
    push_url = repo_url.replace("https://", f"https://oauth2:{GITLAB_TOKEN}@")
    subprocess.run(["git", "push", push_url, "main"], check=True)
    
    # Cleanup kara
    os.chdir("..")
    subprocess.run(["rm", "-rf", target_dir, local_dir], check=True)
    print(f"Successfully created {tool} repo structure!")

def main():
    if len(sys.argv) < 3:
        print("Usage: python3 create_infra_repo.py <INFRA_TOOL> <APP_NAME>")
        sys.exit(1)
        
    tool = sys.argv[1]       # TERRAFORM or ANSIBLE
    app_name = sys.argv[2]   # udaharanarth: payment-service
    
    repo_name = f"{app_name}-{tool.lower()}-infra"
    
    # 1. Repo banav
    repo_url = create_gitlab_repo(repo_name)
    
    # 2. Create Folder structure 
    local_dir = create_folder_structure(repo_name, tool)
    
    # 3. Push 
    push_to_gitlab(repo_url, local_dir, repo_name, tool)

if __name__ == "__main__":
    main()