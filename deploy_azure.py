#!/usr/bin/env python3
"""
Azure Kubernetes Cluster Deployment Script

This script automates the deployment of a Kubernetes learning environment on Azure
with monitoring stack (Prometheus, Grafana, Kube State Metrics), Kite dashboard, and a sample API.

Perfect for learning and experimenting with Kubernetes concepts.
"""

import subprocess
import sys
import hashlib
import time
import requests
from typing import Optional


class Colors:
    """ANSI color codes for terminal output"""
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'


def print_header(message: str):
    """Print a formatted header"""
    print(f"\n{Colors.HEADER}{Colors.BOLD}{'=' * 80}{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}{message.center(80)}{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}{'=' * 80}{Colors.ENDC}\n")


def print_success(message: str):
    """Print a success message"""
    print(f"{Colors.OKGREEN}✓ {message}{Colors.ENDC}")


def print_warning(message: str):
    """Print a warning message"""
    print(f"{Colors.WARNING}⚠ {message}{Colors.ENDC}")


def print_error(message: str):
    """Print an error message"""
    print(f"{Colors.FAIL}✗ {message}{Colors.ENDC}")


def print_info(message: str):
    """Print an info message"""
    print(f"{Colors.OKCYAN}ℹ {message}{Colors.ENDC}")


def run_command(command: str, description: str, check: bool = True) -> tuple[int, str, str]:
    """
    Run a shell command and return the result

    Args:
        command: Shell command to run
        description: Human-readable description of the command
        check: Whether to check for errors

    Returns:
        Tuple of (return_code, stdout, stderr)
    """
    print_info(f"{description}...")

    result = subprocess.run(
        command,
        shell=True,
        capture_output=True,
        text=True
    )

    if check and result.returncode != 0:
        print_error(f"Command failed: {description}")
        print(f"Error: {result.stderr}")
        if "are you logged in?" in result.stderr.lower():
            print_error("Please run 'az login' first")
        sys.exit(1)

    return result.returncode, result.stdout.strip(), result.stderr.strip()


def get_public_ip() -> Optional[str]:
    """Get the current public IP address"""
    try:
        response = requests.get('https://api.ipify.org?format=json', timeout=5)
        return response.json()['ip']
    except Exception as e:
        print_warning(f"Could not detect public IP: {e}")
        return None


def generate_unique_name(base: str, region: str) -> str:
    """Generate a unique name using hash of timestamp"""
    timestamp = str(time.time())
    hash_suffix = hashlib.md5(timestamp.encode()).hexdigest()[:8]
    # ACR names can only contain alphanumeric characters
    region_clean = region.replace('-', '')
    return f"{base}{hash_suffix}{region_clean}".lower()


def get_user_input(prompt: str, default: Optional[str] = None) -> str:
    """Get user input with optional default value"""
    if default:
        user_input = input(f"{prompt} [{default}]: ").strip()
        return user_input if user_input else default
    return input(f"{prompt}: ").strip()


def main():
    """Main deployment workflow"""

    print_header("Azure Kubernetes Cluster Deployment")

    print(f"\n{Colors.BOLD}This script will deploy a Kubernetes learning environment with:{Colors.ENDC}")
    print("  • Azure Kubernetes Service (AKS)")
    print("  • Azure Container Registry (ACR)")
    print("  • Nginx Ingress Controller")
    print("  • Prometheus (Monitoring)")
    print("  • Grafana (Dashboards)")
    print("  • Kube State Metrics")
    print("  • Kite (Kubernetes Dashboard)")
    print("  • Sample FastAPI Application")
    print(f"\n{Colors.WARNING}Note: This setup is for learning and experimentation, not production use.{Colors.ENDC}")

    # Step 1: Gather configuration
    print_header("Configuration")

    region = get_user_input("Azure region", "westeurope")
    node_count = get_user_input("Number of nodes", "3")
    node_vm_size = get_user_input("Node VM size", "Standard_B2s")

    # Auto-detect public IP
    detected_ip = get_public_ip()
    if detected_ip:
        print_success(f"Detected your public IP: {detected_ip}")
        use_detected = get_user_input("Use this IP for API server access? (y/n)", "y").lower()

        if use_detected == 'y':
            authorized_ip = f"{detected_ip}/32"
        else:
            authorized_ip = get_user_input("Enter authorized IP range (CIDR format)")
    else:
        authorized_ip = get_user_input("Enter authorized IP range for API server access (CIDR format)")

    # Generate resource names
    resource_group = f"rg-aks-ml-{region}"
    cluster_name = f"aks-ml-{region}"
    acr_name = generate_unique_name("acrml", region)

    print(f"\n{Colors.BOLD}Resource names (auto-generated):{Colors.ENDC}")
    print(f"  Resource Group: {resource_group}")
    print(f"  AKS Cluster: {cluster_name}")
    print(f"  ACR Registry: {acr_name}")

    confirm = get_user_input(f"\n{Colors.BOLD}Proceed with deployment? (y/n){Colors.ENDC}", "y").lower()
    if confirm != 'y':
        print_warning("Deployment cancelled")
        return

    # Step 2: Create Resource Group
    print_header("Creating Azure Resources")

    run_command(
        f"az group create --name {resource_group} --location {region}",
        f"Creating resource group: {resource_group}"
    )
    print_success(f"Resource group {resource_group} created")

    # Step 3: Create Azure Container Registry
    run_command(
        f"az acr create --resource-group {resource_group} --name {acr_name} --sku Basic",
        f"Creating Azure Container Registry: {acr_name}"
    )
    print_success(f"ACR {acr_name} created")

    # Step 4: Create AKS Cluster
    print_info("Creating AKS cluster (this may take 5-10 minutes)...")
    run_command(
        f"az aks create "
        f"--resource-group {resource_group} "
        f"--name {cluster_name} "
        f"--location {region} "
        f"--node-count {node_count} "
        f"--node-vm-size {node_vm_size} "
        f"--api-server-authorized-ip-ranges {authorized_ip} "
        f"--network-plugin kubenet "
        f"--enable-managed-identity "
        f"--generate-ssh-keys "
        f"--output table",
        f"Creating AKS cluster: {cluster_name}"
    )
    print_success(f"AKS cluster {cluster_name} created")

    # Step 5: Get AKS credentials
    run_command(
        f"az aks get-credentials --resource-group {resource_group} --name {cluster_name} --overwrite-existing",
        "Configuring kubectl credentials"
    )
    print_success("kubectl configured")

    # Step 6: Attach ACR to AKS
    run_command(
        f"az aks update --resource-group {resource_group} --name {cluster_name} --attach-acr {acr_name}",
        "Attaching ACR to AKS cluster"
    )
    print_success(f"ACR {acr_name} attached to AKS")

    # Step 7: Build and push sample API image
    print_header("Building and Deploying Applications")

    run_command(
        f"az acr build --registry {acr_name} --image simple-api:latest .",
        "Building and pushing simple-api image to ACR"
    )
    print_success("simple-api image built and pushed")

    # Step 8: Update deployment manifest with ACR name
    print_info("Updating deployment manifest with ACR name...")
    with open('manifests/deployment.yaml', 'r') as f:
        deployment_content = f.read()

    # Replace ACR name
    deployment_content = deployment_content.replace(
        'acrk8smlwesteu.azurecr.io',
        f'{acr_name}.azurecr.io'
    )

    with open('manifests/deployment.yaml', 'w') as f:
        f.write(deployment_content)
    print_success("Deployment manifest updated")

    # Step 9: Install Nginx Ingress Controller
    print_info("Installing Nginx Ingress Controller...")
    run_command(
        "kubectl apply -f https://raw.githubusercontent.com/kubernetes/ingress-nginx/controller-v1.14.0/deploy/static/provider/cloud/deploy.yaml",
        "Deploying Nginx Ingress Controller"
    )

    print_info("Waiting for ingress controller to get LoadBalancer IP (this may take a few minutes)...")
    for i in range(60):
        _, output, _ = run_command(
            "kubectl get svc -n ingress-nginx ingress-nginx-controller -o jsonpath='{.status.loadBalancer.ingress[0].ip}'",
            f"Checking for LoadBalancer IP (attempt {i+1}/60)",
            check=False
        )
        if output and output != "''":
            lb_ip = output.strip("'")
            print_success(f"LoadBalancer IP obtained: {lb_ip}")
            break
        time.sleep(5)
    else:
        print_error("Failed to obtain LoadBalancer IP after 5 minutes")
        sys.exit(1)

    # Step 10: Create monitoring namespace
    run_command(
        "kubectl create namespace monitoring --dry-run=client -o yaml | kubectl apply -f -",
        "Creating monitoring namespace"
    )

    # Step 11: Update Grafana and Prometheus with LoadBalancer IP
    print_info("Updating Grafana and Prometheus configurations with LoadBalancer IP...")

    # Update Grafana
    with open('grafana-deployment.yaml', 'r') as f:
        grafana_content = f.read()

    # Replace IP addresses
    import re
    grafana_content = re.sub(
        r'value: http://[\d.]+/grafana',
        f'value: http://{lb_ip}/grafana',
        grafana_content
    )

    with open('grafana-deployment.yaml', 'w') as f:
        f.write(grafana_content)

    # Update Prometheus
    with open('prometheus-deployment.yaml', 'r') as f:
        prometheus_content = f.read()

    prometheus_content = re.sub(
        r"'--web\.external-url=http://[\d.]+/prometheus'",
        f"'--web.external-url=http://{lb_ip}/prometheus'",
        prometheus_content
    )

    with open('prometheus-deployment.yaml', 'w') as f:
        f.write(prometheus_content)

    print_success("Monitoring configurations updated")

    # Step 12: Deploy monitoring stack
    run_command(
        "kubectl apply -f kube-state-metrics.yaml",
        "Deploying Kube State Metrics"
    )

    run_command(
        "kubectl apply -f prometheus-deployment.yaml",
        "Deploying Prometheus"
    )

    run_command(
        "kubectl apply -f grafana-deployment.yaml",
        "Deploying Grafana"
    )

    print_success("Monitoring stack deployed")

    # Step 13: Deploy Kite
    print_info("Deploying Kite Kubernetes dashboard...")
    run_command(
        "kubectl apply -f https://raw.githubusercontent.com/zxh326/kite/main/deploy/install.yaml",
        "Deploying Kite"
    )
    print_success("Kite deployed")

    # Step 14: Deploy sample API
    run_command(
        "kubectl apply -f manifests/deployment.yaml",
        "Deploying simple-api"
    )

    run_command(
        "kubectl apply -f manifests/service.yaml",
        "Creating simple-api service"
    )

    print_success("simple-api deployed")

    # Step 15: Apply ingress rules
    run_command(
        "kubectl apply -f manifests/ingress.yaml",
        "Applying ingress rules"
    )
    print_success("Ingress rules applied")

    # Step 16: Wait for deployments to be ready
    print_header("Verifying Deployments")

    deployments = [
        ("ingress-nginx", "ingress-nginx-controller"),
        ("monitoring", "prometheus"),
        ("monitoring", "grafana"),
        ("kube-system", "kite"),
        ("default", "simple-api"),
    ]

    for namespace, deployment in deployments:
        print_info(f"Waiting for {deployment} to be ready...")
        run_command(
            f"kubectl rollout status deployment/{deployment} -n {namespace} --timeout=5m",
            f"Checking {deployment} status"
        )
        print_success(f"{deployment} is ready")

    # Final summary
    print_header("Deployment Complete!")

    print(f"\n{Colors.BOLD}Access your services:{Colors.ENDC}\n")
    print(f"  🎯 Kite Dashboard:    http://{lb_ip}/")
    print(f"  📊 Grafana:          http://{lb_ip}/grafana (admin/admin)")
    print(f"  📈 Prometheus:       http://{lb_ip}/prometheus")
    print(f"  🚀 Sample API:       http://{lb_ip}/health")

    print(f"\n{Colors.BOLD}Resource Information:{Colors.ENDC}\n")
    print(f"  Resource Group:      {resource_group}")
    print(f"  AKS Cluster:         {cluster_name}")
    print(f"  ACR Registry:        {acr_name}.azurecr.io")
    print(f"  LoadBalancer IP:     {lb_ip}")
    print(f"  Authorized IP:       {authorized_ip}")

    print(f"\n{Colors.BOLD}Next Steps:{Colors.ENDC}\n")
    print(f"  1. Set up Kite by visiting http://{lb_ip}/ and creating a super admin")
    print(f"  2. Import your cluster into Kite for monitoring")
    print(f"  3. View metrics in Grafana at http://{lb_ip}/grafana")
    print(f"  4. Query metrics in Prometheus at http://{lb_ip}/prometheus")

    print(f"\n{Colors.BOLD}Useful Commands:{Colors.ENDC}\n")
    print(f"  # View all pods")
    print(f"  kubectl get pods --all-namespaces\n")
    print(f"  # View ingress details")
    print(f"  kubectl get ingress --all-namespaces\n")
    print(f"  # Delete the cluster (when done)")
    print(f"  az group delete --name {resource_group} --yes --no-wait\n")

    print_success("Deployment completed successfully!")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print_warning("\n\nDeployment cancelled by user")
        sys.exit(1)
    except Exception as e:
        print_error(f"\n\nUnexpected error: {e}")
        sys.exit(1)
