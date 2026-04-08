############################################################
# AUTO RESPONSE ENGINE (BLOCK IP - IPTABLES / CISCO)
############################################################

import subprocess
import requests
import time

############################################################
# CONFIGURATION
############################################################

class ResponseConfig:

    BLOCK_METHOD = "iptables"  # iptables | cisco

    # Cisco SSH
    CISCO_HOST = "192.168.1.1"
    CISCO_USER = "admin"
    CISCO_PASSWORD = "password"

############################################################
# BLOCK ENGINE
############################################################

class BlockEngine:

    ########################################################
    # IPTABLES BLOCK
    ########################################################
    @staticmethod
    def block_iptables(ip):

        try:
            cmd = ["sudo", "iptables", "-A", "INPUT", "-s", ip, "-j", "DROP"]
            subprocess.run(cmd)

            print(f"[BLOCKED IPTABLES] {ip}")

        except Exception as e:
            print(f"[ERROR IPTABLES] {e}")

    ########################################################
    # CISCO BLOCK (via SSH API simple)
    ########################################################
    @staticmethod
    def block_cisco(ip):

        try:
            # Exemple API REST Cisco (adapter selon modèle)
            url = f"http://{ResponseConfig.CISCO_HOST}/api/block"

            payload = {
                "ip": ip
            }

            requests.post(url, json=payload, timeout=5)

            print(f"[BLOCKED CISCO] {ip}")

        except Exception as e:
            print(f"[ERROR CISCO] {e}")

    ########################################################
    # GLOBAL BLOCK FUNCTION
    ########################################################
    @staticmethod
    def block(ip):

        if ResponseConfig.BLOCK_METHOD == "iptables":
            BlockEngine.block_iptables(ip)

        elif ResponseConfig.BLOCK_METHOD == "cisco":
            BlockEngine.block_cisco(ip)

############################################################
# AUTO RESPONSE FROM SIEM ALERTS
############################################################

class AutoResponder:

    def __init__(self, alerts_df):

        self.alerts_df = alerts_df

    def respond(self):

        print("[INFO] Auto-response started")

        for _, row in self.alerts_df.iterrows():

            ip = row.get("ip")

            attack_type = row.get("type")

            ################################################
            # LOGIQUE DE RÉPONSE
            ################################################

            if attack_type in [
                "Brute Force SSH",
                "Lateral Movement (SSH -> DB)",
                "Attack Blocked by Firewall"
            ]:

                BlockEngine.block(ip)

                time.sleep(1)

        print("[INFO] Auto-response finished")

############################################################
# EXEMPLE
############################################################

if __name__ == "__main__":

    import pandas as pd

    # Simulation alertes SIEM
    alerts = pd.DataFrame([
        {"ip": "192.168.1.100", "type": "Brute Force SSH"},
        {"ip": "10.0.0.5", "type": "Lateral Movement (SSH -> DB)"}
    ])

    responder = AutoResponder(alerts)
    responder.respond()
