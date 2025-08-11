# Event-Driven Data Processor Prototype 🚀

A local prototype of an event-driven data pipeline using Kubernetes, KEDA, NATS, and MinIO.

---
## 1. Prerequisites

First, install the necessary tools for your operating system.

### Docker Desktop
This provides Docker, a local Kubernetes cluster, and `kubectl`.
* [Download Docker Desktop](https://www.docker.com/products/docker-desktop/)
* After installing, open the app and ensure **Kubernetes is enabled** in Settings.

### CLI Tools

**On macOS:**
Use [Homebrew](https://brew.sh/) to install the command-line tools.
```bash
brew install helm nats-cli
```

**On Linux (Ubuntu/Debian):**
Install Helm and the NATS CLI.
```bash
# Install Helm
curl [https://baltocdn.com/helm/signing.asc](https://baltocdn.com/helm/signing.asc) | gpg --dearmor | sudo tee /usr/share/keyrings/helm.gpg > /dev/null
sudo apt-get install apt-transport-https --yes
echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/helm.gpg] [https://baltocdn.com/helm/stable/debian/](https://baltocdn.com/helm/stable/debian/) all main" | sudo tee /etc/apt/sources.list.d/helm-stable-debian.list
sudo apt-get update
sudo apt-get install helm

# Install NATS CLI
sudo curl -sSL -o /usr/local/bin/nats [https://github.com/nats-io/natscli/releases/latest/download/nats-linux-amd64](https://github.com/nats-io/natscli/releases/latest/download/nats-linux-amd64)
sudo chmod +x /usr/local/bin/nats
```

---
## 2. Setup & Run

Follow these steps from your terminal.

**Step 1: Start Infrastructure**
*(Run from the project's root directory)*
```bash
# This starts the NATS and MinIO containers.
docker compose up -d
```

**Step 2: Install KEDA into Kubernetes**
*(Run from any directory; only needs to be done once per cluster)*
```bash
helm repo add kedacore [https://kedacore.github.io/charts](https://kedacore.github.io/charts)
helm repo update
helm install keda kedacore/keda --create-namespace --namespace keda
```

**Step 3: Build the Docker Image**
*(Run from the project's root directory)*
```bash
docker build -t custom-processor:v5 .
```

**Step 4: Configure the Environment**
*(Run from any directory)*
* **Create NATS Stream:**
    ```bash
    nats stream add FILESTREAM --subjects "files.new" --ack --retention limits --storage file --no-deny-purge
    ```
* **Create MinIO Buckets:** Log in to the MinIO console at `http://localhost:9001` (user: `minioadmin`, pass: `minioadmin`) and create two buckets: **`raw-data`** and **`processed-data`**.

**Step 5: Deploy & Test the Application**
*(Run from the `käs/` directory)*
```bash
# Deploy the processor to Kubernetes
kubectl apply -f .

# Upload a sample test.csv file to the `raw-data` bucket in MinIO.

# Trigger the pipeline by publishing a message
nats pub files.new "test.csv"

# Watch the processor pod spin up, run, and terminate
kubectl get pods -w
```

---
## Adding More Processors

This architecture is modular. To add a new processor (e.g., one written in Rust):

1.  Create a new, self-contained folder for it (e.g., `processors/rust-graph/`).
2.  Add a new `Dockerfile` inside that folder for building the new service.
3.  Build a unique Docker image for it (e.g., `rust-graph:v1`).
4.  Add new `Deployment` and `ScaledObject` YAML files to the `k8s/` directory for the new service, pointing to its image and a unique NATS subject.