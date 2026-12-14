# ☁️ JOVAC AWS Project — File Upload System

A cloud-based file upload system built on **Amazon Web Services (AWS)**. A **Flask** web application runs on an **Amazon EC2** instance, and every uploaded file is stored on a separate **1 GiB Amazon EBS volume** mounted at `/data`. The app is publicly reachable through an **Elastic IP** on **TCP port 5000**.

![Python](https://img.shields.io/badge/Python-3.x-blue?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-Web%20Framework-black?logo=flask)
![AWS EC2](https://img.shields.io/badge/AWS-EC2-orange?logo=amazonaws)
![AWS EBS](https://img.shields.io/badge/AWS-EBS-orange?logo=amazonaws)

---

## 📑 Table of Contents

- [Project Objective](#-project-objective)
- [Features](#-features)
- [Architecture](#️-architecture)
- [Tech Stack](#️-tech-stack)
- [Project Structure](#-project-structure)
- [How It Works](#️-how-it-works)
- [Run Locally](#-run-locally)
- [Deploy on AWS](#-deploy-on-aws)
- [Configuration](#-configuration)
- [Security Notes](#-security-notes)
- [Future Improvements](#-future-improvements)
- [Team](#-team)

---

## 🎯 Project Objective

To develop a Flask-based file upload system on Amazon EC2, with uploaded files stored on a separate 1 GiB EBS volume and made publicly accessible through an Elastic IP on TCP port 5000.

## ✨ Features

- Simple, clean web interface to upload files
- Supported file types: **PDF, PNG, JPG, JPEG, DOC, DOCX**
- Maximum upload size: **10 MB** per file
- Filenames sanitised with Werkzeug's `secure_filename`
- Clear feedback messages (success, no file selected, file type not allowed)
- Files persist on a dedicated EBS volume, separate from the instance's root disk

## 🏗️ Architecture

```text
 ┌──────────────┐        HTTP :5000        ┌─────────────────────────────┐
 │    User /    │ ───────────────────────► │      Elastic IP (static)    │
 │   Browser    │                          └──────────────┬──────────────┘
 └──────────────┘                                         │
                                                          ▼
                                  ┌───────────────────────────────────────┐
                                  │            Amazon EC2 Instance        │
                                  │  ┌─────────────────────────────────┐  │
                                  │  │   Flask App (app.py) :5000      │  │
                                  │  └───────────────┬─────────────────┘  │
                                  │                  │ saves files        │
                                  │                  ▼                    │
                                  │  ┌─────────────────────────────────┐  │
                                  │  │  EBS Volume (1 GiB) → /data     │  │
                                  │  │        /data/uploads/           │  │
                                  │  └─────────────────────────────────┘  │
                                  └───────────────────────────────────────┘
              Security Group: inbound TCP 22 (SSH) and TCP 5000 (app)
```

## 🛠️ Tech Stack

| Layer          | Technology                     |
| -------------- | ------------------------------ |
| Backend        | Python, Flask, Werkzeug        |
| Frontend       | HTML5, CSS3, Jinja2 templates  |
| Compute        | Amazon EC2                     |
| Storage        | Amazon EBS (1 GiB volume)      |
| Networking     | Elastic IP, Security Groups    |

## 📁 Project Structure

```text
AWSproject/
├── app.py              # Flask application (routes, validation, file saving)
├── requirements.txt    # Python dependencies
├── templates/
│   └── index.html      # Upload page UI
└── README.md
```

## ⚙️ How It Works

1. The user opens `http://<ELASTIC_IP>:5000` and picks a file.
2. The form sends a `POST` request to `/upload`.
3. Flask checks that a file was chosen and that its extension is allowed.
4. The filename is sanitised with `secure_filename`.
5. The file is saved to `/data/uploads` on the EBS volume.
6. The page shows a success or error message.

| Route     | Method | Description                           |
| --------- | ------ | ------------------------------------- |
| `/`       | GET    | Shows the upload page                 |
| `/upload` | POST   | Validates and saves the uploaded file |

## 💻 Run Locally

```bash
# 1. Clone the repository
git clone https://github.com/ChauhanDev07/AWSproject.git
cd AWSproject

# 2. Create and activate a virtual environment
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the app
python app.py
```

Open <http://localhost:5000> in your browser.

> **Note:** The upload folder is `/data/uploads`. On a local machine (especially Windows), change `UPLOAD_FOLDER` in `app.py` to a local path such as `uploads`.

## 🚀 Deploy on AWS

### 1. Launch an EC2 instance
- AMI: Amazon Linux 2023 or Ubuntu
- Instance type: `t2.micro` / `t3.micro` (Free Tier)
- Create or select a key pair for SSH

### 2. Configure the Security Group
| Type       | Protocol | Port | Source    |
| ---------- | -------- | ---- | --------- |
| SSH        | TCP      | 22   | Your IP   |
| Custom TCP | TCP      | 5000 | 0.0.0.0/0 |

### 3. Create and attach a 1 GiB EBS volume
Create the volume in the **same Availability Zone** as the instance, then attach it (for example as `/dev/xvdf`).

### 4. Format and mount the volume
```bash
lsblk                                   # find the new disk (e.g. xvdf / nvme1n1)
sudo mkfs -t xfs /dev/xvdf              # format (first time only!)
sudo mkdir -p /data
sudo mount /dev/xvdf /data
sudo mkdir -p /data/uploads
sudo chown -R $USER:$USER /data

# Mount automatically after reboot
echo "UUID=$(sudo blkid -s UUID -o value /dev/xvdf) /data xfs defaults,nofail 0 2" | sudo tee -a /etc/fstab
```

### 5. Allocate and associate an Elastic IP
EC2 → **Elastic IPs** → *Allocate Elastic IP address* → *Associate* it with your instance.

### 6. Install and run the app
```bash
sudo yum install -y python3-pip git     # Ubuntu: sudo apt update && sudo apt install -y python3-pip python3-venv git
git clone https://github.com/ChauhanDev07/AWSproject.git
cd AWSproject
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
nohup python app.py > app.log 2>&1 &
```

The app is now live at `http://<ELASTIC_IP>:5000` 🎉

### 7. Verify uploads
```bash
ls -lh /data/uploads
df -h /data
```

## 🔧 Configuration

| Setting              | Value                            | Where    |
| -------------------- | -------------------------------- | -------- |
| `UPLOAD_FOLDER`      | `/data/uploads`                  | `app.py` |
| `ALLOWED_EXTENSIONS` | `pdf, png, jpg, jpeg, doc, docx` | `app.py` |
| `MAX_CONTENT_LENGTH` | `10 MB`                          | `app.py` |
| Host / Port          | `0.0.0.0` / `5000`               | `app.py` |

## 🔒 Security Notes

- Restrict SSH (port 22) to your own IP address.
- Flask's built-in server is meant for development. For production, run it behind **Gunicorn** and **Nginx**.
- Files with the same name overwrite each other; use unique names (e.g. UUIDs) if that matters.
- Never commit AWS keys or `.pem` files to the repository.

## 🌱 Future Improvements

- List and download uploaded files
- Store files in **Amazon S3** for scalability
- User login and per-user folders
- HTTPS with a domain name and SSL certificate
- Run as a `systemd` service with Gunicorn

---

## 👥 Team

A big thanks to my teammates 🙌

- **Devansh Varshney**
- **Aaryan Rawal**
- **Akash Chauhan**
- **Dev Singh Chauhan**

---

<p align="center">Made with ❤️ as part of the <b>JOVAC AWS Project</b></p>
