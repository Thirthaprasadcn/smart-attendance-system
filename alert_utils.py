import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

class AlertManager:
    def __init__(self, smtp_server="smtp.gmail.com", port=587, sender_email="", password=""):
        self.smtp_server = smtp_server
        self.port = port
        self.sender_email = sender_email
        self.password = password

    def send_email(self, receiver_email, subject, body):
        if not self.sender_email or not self.password:
            print("AlertManager: Sender email or password not configured. Skipping alert.")
            return False
            
        try:
            msg = MIMEMultipart()
            msg['From'] = self.sender_email
            msg['To'] = receiver_email
            msg['Subject'] = subject
            msg.attach(MIMEText(body, 'plain'))

            server = smtplib.SMTP(self.smtp_server, self.port)
            server.starttls()
            server.login(self.sender_email, self.password)
            server.send_message(msg)
            server.quit()
            print(f"Alert sent to {receiver_email}")
            return True
        except Exception as e:
            print(f"Failed to send email: {e}")
            return False
