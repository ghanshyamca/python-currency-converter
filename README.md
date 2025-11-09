# Currency Converter API - Flask Application

A RESTful API built with Flask for converting currencies. This application is designed to be deployed on AWS EC2 with load balancing via ELB (Elastic Load Balancer).

## 🌟 Features

- RESTful API for currency conversion
- Support for multiple currencies (USD, INR, EUR, GBP, JPY, AUD, CAD, CHF, CNY)
- Health check endpoint for load balancer monitoring
- JSON response format
- Easy to extend with real-time exchange rate APIs
- Production-ready with Gunicorn WSGI server

## 📋 API Endpoints

### 1. Currency Conversion
```
GET /<from_currency>/<to_currency>/<amount>
```

**Example Request:**
```
http://your-server-ip/Dollar/INR/12
```

**Example Response:**
```json
{
  "from": "USD",
  "to": "INR",
  "amount": 12,
  "result": 997.44
}
```

### 2. Health Check (for Load Balancer)
```
GET /health
```

**Response:**
```json
{
  "status": "healthy",
  "service": "currency-converter"
}
```

### 3. Supported Currencies
```
GET /currencies
```

### 4. Home/Documentation
```
GET /
```

## 🚀 Local Development Setup

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Installation

1. **Clone the repository:**
```bash
git clone <your-repo-url>
cd python-currency-converter
```

2. **Create a virtual environment:**
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies:**
```bash
pip install -r requirements.txt
```

4. **Run the application:**
```bash
python app.py
```

The application will start on `http://localhost:5000`

### Testing Locally

Test with curl:
```bash
curl http://localhost:5000/Dollar/INR/12
```

Or open in browser:
```
http://localhost:5000/Dollar/INR/12
```

## 🧪 Testing with Postman

1. **Open Postman**
2. **Create a new GET request:**
   - URL: `http://your-server-ip:5000/Dollar/INR/12`
   - Method: GET
3. **Send the request**
4. **Verify the JSON response**

### Sample Postman Requests

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/Dollar/INR/100` | Convert 100 USD to INR |
| GET | `/EUR/USD/50` | Convert 50 EUR to USD |
| GET | `/health` | Health check |
| GET | `/currencies` | Get supported currencies |

## ☁️ AWS EC2 Deployment with Load Balancer

### Step 1: Create EC2 Instance

1. **Login to AWS Console**
2. **Navigate to EC2 Dashboard**
3. **Launch Instance:**
   - **Name:** currency-converter-app
   - **AMI:** Ubuntu Server 22.04 LTS (Free tier eligible)
   - **Instance Type:** t2.micro (or t2.small for better performance)
   - **Key pair:** Create or select existing key pair
   - **Network settings:**
     - Allow SSH (port 22) from your IP
     - Allow HTTP (port 80) from anywhere
     - Allow Custom TCP (port 5000) from anywhere
   - **Storage:** 8-20 GB

4. **Launch the instance**

### Step 2: Connect to EC2 and Setup Application

```bash
# Connect to your EC2 instance
ssh -i "your-key.pem" ubuntu@your-ec2-public-ip

# Update system packages
sudo apt update && sudo apt upgrade -y

# Install Python and pip
sudo apt install python3 python3-pip python3-venv git -y

# Clone your repository
git clone <your-repo-url>
cd python-currency-converter

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Test the application
python app.py
```

### Step 3: Run with Gunicorn (Production Server)

```bash
# Install gunicorn (already in requirements.txt)
pip install gunicorn

# Run with gunicorn
gunicorn --bind 0.0.0.0:5000 app:app

# For production with multiple workers
gunicorn --bind 0.0.0.0:5000 --workers 4 --timeout 60 app:app
```

### Step 4: Create Systemd Service (Run on Boot)

Create a service file:
```bash
sudo nano /etc/systemd/system/currency-converter.service
```

Add this content:
```ini
[Unit]
Description=Currency Converter Flask App
After=network.target

[Service]
User=ubuntu
WorkingDirectory=/home/ubuntu/python-currency-converter
Environment="PATH=/home/ubuntu/python-currency-converter/venv/bin"
ExecStart=/home/ubuntu/python-currency-converter/venv/bin/gunicorn --bind 0.0.0.0:5000 --workers 4 app:app

[Install]
WantedBy=multi-user.target
```

Enable and start the service:
```bash
sudo systemctl daemon-reload
sudo systemctl enable currency-converter
sudo systemctl start currency-converter
sudo systemctl status currency-converter
```

### Step 5: Create AMI (Amazon Machine Image)

1. **Go to EC2 Dashboard**
2. **Select your instance**
3. **Actions → Image and templates → Create image**
4. **Image name:** currency-converter-ami
5. **Create image**

### Step 6: Setup Auto Scaling Group

1. **Navigate to EC2 → Auto Scaling Groups**
2. **Create Auto Scaling Group:**
   - **Name:** currency-converter-asg
   - **Launch template:** Create new launch template from your AMI
   - **Network:** Select VPC and subnets (multiple AZs for HA)
   - **Desired capacity:** 2
   - **Minimum capacity:** 2
   - **Maximum capacity:** 4
   - **Scaling policies:**
     - Target tracking: CPU Utilization > 70%

### Step 7: Setup Application Load Balancer (ELB)

1. **Navigate to EC2 → Load Balancers**
2. **Create Load Balancer**
3. **Select Application Load Balancer**
4. **Configure:**
   - **Name:** currency-converter-alb
   - **Scheme:** Internet-facing
   - **IP address type:** IPv4
   - **Listeners:** HTTP (port 80)
   - **Availability Zones:** Select 2+ zones
   - **Security Group:** Allow HTTP from anywhere

5. **Configure Target Group:**
   - **Name:** currency-converter-tg
   - **Protocol:** HTTP
   - **Port:** 5000
   - **Health check path:** /health
   - **Health check interval:** 30 seconds

6. **Register targets:** Select your Auto Scaling Group

7. **Create Load Balancer**

### Step 8: Update Auto Scaling Group with Load Balancer

1. **Go to Auto Scaling Groups**
2. **Select your ASG**
3. **Edit → Load balancing**
4. **Attach the ALB target group**
5. **Health check type:** ELB
6. **Save**

### Step 9: Test the Load Balanced Application

```bash
# Get your Load Balancer DNS name from AWS console
# Example: currency-converter-alb-1234567890.us-east-1.elb.amazonaws.com

# Test with curl
curl http://your-alb-dns-name/Dollar/INR/12

# Test with Postman
GET http://your-alb-dns-name/Dollar/INR/12
```

## 🔧 Configuration

### Adding More Currencies

Edit the `EXCHANGE_RATES` dictionary in `app.py`:

```python
EXCHANGE_RATES = {
    'USD': 1.0,
    'INR': 83.12,
    'EUR': 0.85,
    # Add more currencies here
}
```

### Using Real-Time Exchange Rates

1. Sign up for a free API key at [exchangerate-api.com](https://www.exchangerate-api.com/)
2. Set environment variable:
```bash
export EXCHANGE_RATE_API_KEY='your-api-key'
```
3. Uncomment the API integration code in `app.py`

## 📊 Monitoring

### CloudWatch Integration

1. Install CloudWatch agent on EC2
2. Monitor metrics:
   - CPU Utilization
   - Network Traffic
   - Request Count
   - Target Response Time

### Application Logs

```bash
# View application logs
sudo journalctl -u currency-converter -f

# Gunicorn logs
tail -f /var/log/gunicorn/access.log
```

## 🔒 Security Best Practices

1. **Use HTTPS:** Configure SSL/TLS certificate with AWS Certificate Manager
2. **Security Groups:** Restrict SSH access to your IP only
3. **IAM Roles:** Use IAM roles instead of access keys
4. **Update regularly:** Keep packages updated
5. **Environment Variables:** Store sensitive data in environment variables

## 📝 Git Repository Setup

```bash
# Initialize git repository
git init

# Add files
git add .

# Commit
git commit -m "Initial commit: Currency converter Flask API"

# Add remote (GitHub/GitLab)
git remote add origin <your-repo-url>

# Push
git push -u origin main
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request

## 📜 License

MIT License

## 📧 Contact

For issues and questions, please create an issue in the repository.

---

**Happy Converting! 💱**

