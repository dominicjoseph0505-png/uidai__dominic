# Aadhaar Enrolment & Update Dashboard

A real-time analytics dashboard for visualizing Aadhaar ecosystem metrics, including enrolment trends, demographic updates, and regional density. Built with Python, Dash, and Plotly.

## 🚀 Features
- **Interactive Visualizations**: Enrolment trends, forecasts, and state-wise density maps.
- **AI-Powered Insights**: Automated executive summaries of operational health.
- **Anomaly Detection**: Identifies unusual spikes or drops in enrolment activity.
- **Geo-Spatial Analysis**: Choropleth maps for state-level data.

## 🛠️ Setup & Installation

1.  **Prerequisites**: Python 3.8 or higher.
2.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```
3.  **Run the Dashboard**:
    ```bash
    python dashboard.py
    ```
4.  **Access**: Open `http://127.0.0.1:8050/` in your browser.

## 📂 Project Structure
- `dashboard.py`: Main application entry point.
- `ai_engine.py`: Logic for generating text-based insights.
- `assets/`: CSS styles and static files.
- `download_geojson.py`: Helper script to download map data.

---

## ☁️ How to Publish to GitHub (collaborator guide)

To make this code accessible to others for editing, follow these steps:

### Step 1: Initialize Git
Open your terminal in this folder and run:
```bash
git init
git add .
git commit -m "Initial commit: Dashboard v1.0"
```

### Step 2: Create a Repository on GitHub
1.  Log in to [GitHub.com](https://github.com).
2.  Click the **+** icon (top right) -> **New repository**.
3.  Name it (e.g., `aadhaar-dashboard`).
4.  Choose **Public** (for everyone) or **Private** (for invited team members).
5.  Click **Create repository**.

### Step 3: Push Code
Copy the commands shown on GitHub under "…or push an existing repository from the command line" and run them:
```bash
git remote add origin https://github.com/YOUR_USERNAME/aadhaar-dashboard.git
git branch -M main
git push -u origin main
```

### Step 4: Invite Collaborators (for Private Repos)
1.  Go to your repo on GitHub.
2.  Click **Settings** -> **Collaborators**.
3.  Click **Add people** and enter their email or username.
4.  They will receive an invite to read and edit the code.
