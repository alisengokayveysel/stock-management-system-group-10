Markdown
# Stock Management System (Group 10)

Stok takip ve yonetim web uygulamasi.

## Application URL

**Custom Domain URL:** http://cmpe341group.space:5000
- **Direct Server IP URL:** http://13.61.12.22:5000
- **Local:** http://localhost:5000

## How to Run (Local)

```bash
docker compose up --build
```

## Live Deployment (AWS EC2)

The application is deployed on an **AWS EC2** instance (`t3.micro`, Ubuntu Server) using **Docker Compose**.

### Server Deployment Steps
```bash
sudo apt update && sudo apt install -y git docker.io docker-compose-v2
sudo systemctl enable --now docker
git clone [https://github.com/alisengokayveysel/stock-management-system-group-10.git](https://github.com/alisengokayveysel/stock-management-system-group-10.git)
cd stock-management-system-group-10
sudo docker compose up -d --build
```

## Test Credentials

### Admin
- **Username:** batuhankiyak
- **Password:** Admin123!

### Staff / Standard User
- **Usernames:** incigunes, alikeremonat, gokayalisen
- **Password:** Staff123!
