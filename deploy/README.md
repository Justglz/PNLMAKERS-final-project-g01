# Deployment

These steps install the dashboard as a systemd service on Ubuntu 24.04.
The code belongs to root. The service runs as `svc-dash`, a user that cannot log in
and can only write to its cache folder.

## Install

```bash
# 1. System packages
sudo apt update
sudo apt install -y git curl python3.12 python3.12-venv

# 2. Service user
sudo useradd --system --no-create-home --shell /usr/sbin/nologin svc-dash

# 3. Code and dependencies
sudo git clone https://github.com/Justglz/PNLMAKERS-final-project-g01.git /opt/dashboard
cd /opt/dashboard
sudo python3.12 -m venv .venv
sudo .venv/bin/pip install -r requirements.txt

# 4. Service
sudo cp deploy/dashboard.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now dashboard
```

Check that it works:

```bash
systemctl status dashboard
curl http://127.0.0.1:8050
```

The dashboard only listens on the server itself. To open it from your computer, run this
command there, then open http://127.0.0.1:8050:

```bash
ssh -L 8050:127.0.0.1:8050 user@server
```

## Settings

To change a value from `.env.example`, write it in `/etc/dashboard.env`, for example
`REFRESH_MS=30000`, then restart the service. Keep the `CACHE_DIR` set by the service.

## Everyday commands

```bash
sudo systemctl restart dashboard
sudo systemctl stop dashboard
sudo journalctl -u dashboard -n 50    # last 50 log lines
sudo journalctl -u dashboard -f       # follow the logs
```

## Check the automatic restart

```bash
sudo systemctl kill --signal=SIGKILL dashboard
sleep 5
systemctl status dashboard    # active again, with a new PID
```

## Change version or roll back

The same commands install a new version or go back to the previous one.
Replace `v1.0.0` with the tag you want:

```bash
cd /opt/dashboard
sudo git fetch --tags
git tag                       # list the versions
sudo git checkout v1.0.0
sudo .venv/bin/pip install -r requirements.txt
sudo cp deploy/dashboard.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl restart dashboard
```
