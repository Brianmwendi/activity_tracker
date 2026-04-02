from flask import Flask
import mysql.connector
import os
from dotenv import load_dotenv


# Load environment variables
load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY")

db = mysql.connector.connect(
    host=os.getenv("DB_HOST"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    database=os.getenv("DB_NAME"),
    port=int(os.getenv("DB_PORT", 3306))
)
cursor = db.cursor(dictionary=True)

# Make db and cursor accessible to routes
app.config['DB'] = db
app.config['CURSOR'] = cursor

# Import and register routes
from routes.auth import auth_bp
from routes.dashboard import dashboard_bp
from routes.activity import activity_bp

app.register_blueprint(auth_bp)
app.register_blueprint(dashboard_bp)
app.register_blueprint(activity_bp)
if __name__ == "__main__":
    app.run()