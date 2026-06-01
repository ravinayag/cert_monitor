import os
import ssl
import socket
import datetime
import boto3
import traceback

from cryptography import x509
from cryptography.hazmat.backends import default_backend

THRESHOLD_DAYS = int(os.getenv("THRESHOLD_DAYS", "45"))
SNS_TOPIC_ARN = os.getenv("SNS_TOPIC_ARN")
TARGETS = os.getenv("TARGETS", "")
REGION = os.getenv("AWS_REGION", "us-east-2")
ENVIRONMENT_CLUSTER = os.getenv("ENVIRONMENT", "unknown")

CA_FILE = "/certs/ca/tls_ca.crt"

sns = boto3.client("sns", region_name=REGION)


def get_ssl_context():
    """Create SSL context with custom CA"""
    try:
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
        context.load_verify_locations(cafile=CA_FILE)
        context.verify_mode = ssl.CERT_REQUIRED
        context.check_hostname = False  # important for internal k8s services
        return context
    except Exception:
        print("❌ Failed to load CA file")
        print(traceback.format_exc())
        raise


def get_cert_expiry(host, port):
    context = get_ssl_context()

    try:
        with socket.create_connection((host, port), timeout=10) as sock:
            print(f"✅ TCP connected to {host}:{port}")

            with context.wrap_socket(sock, server_hostname=host) as ssock:
                print(f"🔐 TLS handshake successful with {host}")

                cert_bin = ssock.getpeercert(binary_form=True)
                print(f"📜 Certificate received ({len(cert_bin)} bytes)")

                cert = x509.load_der_x509_certificate(cert_bin, default_backend())

                expiry = cert.not_valid_after
                return expiry

    except Exception:
        print(f"❌ Error while processing {host}:{port}")
        print(traceback.format_exc())
        raise


def send_alert(message):
    if not SNS_TOPIC_ARN:
        print("⚠️ SNS_TOPIC_ARN not set, skipping alert")
        return

    sns.publish(
        TopicArn=SNS_TOPIC_ARN,
        Subject="Blockchain TLS Certificate Expiry Alert",
        Message=message
    )


def main():
    if not TARGETS:
        print("⚠️ No targets provided")
        return

    alerts = []
    targets = TARGETS.split(",")

    for target in targets:
        try:
            host, port = target.strip().split(":")
            port = int(port)

            expiry = get_cert_expiry(host, port)
            days_left = (expiry - datetime.datetime.utcnow()).days

            print(f"📅 {host}:{port} expires on {expiry} ({days_left} days left)")

            if days_left < THRESHOLD_DAYS:
                alerts.append(
                    f">>> {days_left} days → {host}:{port} (expires on {expiry}) <<<"
                )

        except Exception as e:
            alerts.append(f"{target} error: {str(e)}")

    if alerts:
        message = f"""
            🚨 TLS CERTIFICATE EXPIRY ALERT 🚨

            This is an automated notification to inform you that the SSL/TLS certificate 
            for the Blockchain internal certificates is set to expire:
            ENVIRONMENT_CLUSTER: {ENVIRONMENT_CLUSTER}
            {chr(10).join(alerts)}

            To avoid any service disruption, please ensure the certificate is renewed 
            and updated before the expiration date.

            Recommended Action:
            - Initiate the certificate renewal process at the earliest
            - Deploy the updated certificate across all relevant servers/services
            - Verify successful installation after update

            Failure to renew the certificate on time may result in service interruptions 
            and security warnings for end users.
            """
        print("🚨 Sending SNS Alerts:\n", message)
        send_alert(message)
    else:
        print("✅ All certificates healthy, No Notification Triggered")


if __name__ == "__main__":
    print("🔍 Starting TLS certificate check...")
    print("Using CA file:", CA_FILE)
    print("Targets:", TARGETS)
    main()
