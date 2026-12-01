import sys
import os
import subprocess

def run_command(command):
    print(f"▶ Executing: {command}")
    result = subprocess.run(command, shell=True)
    if result.returncode != 0:
        print(f"❌ Error executing: {command}")
        sys.exit(1)

def main():
    # Jenkins parameters
    if len(sys.argv) < 4:
        print("Usage: python3 run_pipeline.py <microservice> <environment> <action>")
        sys.exit(1)
        
    microservice = sys.argv[1]
    environment = sys.argv[2]
    action = sys.argv[3]
    
    print(f"🚀 Starting {action} for {microservice} in {environment} ---")
    
    service_path = f"services/{microservice}"
    if not os.path.exists(service_path):
        print(f"❌ Error: {service_path} does not exist!")
        sys.exit(1)

    # Build stage
    if action in ["BUILD", "DEPLOY"]:
        print(f"📦 Building {microservice}...")
        os.chdir(service_path)
        # Java 21 path
        os.environ["JAVA_HOME"] = "/usr/lib/jvm/java-21-openjdk-amd64"
        os.environ["PATH"] = f"{os.environ['JAVA_HOME']}/bin:" + os.environ["PATH"]
        run_command("mvn -B clean test package")
        os.chdir("../..") # return main folder

    # deploy stage
    if action == "DEPLOY":
        print(f"🚢 Deploying {microservice} to {environment}...")
        # run deploy.sh script
        run_command(f"bash {service_path}/deploy.sh {environment}")
        
    elif action == "RESTART":
        print(f"🔄 Restarting {microservice}...")
        run_command(f"bash {service_path}/restart.sh {environment}")
        
    elif action == "ROLLBACK":
        print(f"⏪ Rolling back {microservice}...")
        run_command(f"bash {service_path}/rollback.sh {environment}")

    print(f"✅ {action} completed successfully for {microservice}!")

if __name__ == "__main__":
    main()