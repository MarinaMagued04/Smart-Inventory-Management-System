# Monitoring: Prometheus, Alertmanager, Grafana

Runs in the `monitoring` namespace and watches the app in `smart-inventory`.

```
inventory / alerts pods ──/metrics──▶ Prometheus ──firing alerts──▶ Alertmanager ──▶ Telegram
                                          │
                                          └──queries──▶ Grafana dashboards
```

| Component | What it does | URL (local) |
|---|---|---|
| Prometheus | Scrapes `/metrics` from every pod annotated `prometheus.io/scrape: "true"`, plus CPU/memory of every container (cAdvisor). Evaluates the rules in `prometheus/alert-rules.yml`. | http://localhost:30090 |
| Alertmanager | Receives firing alerts from Prometheus and sends them to Telegram. | http://localhost:30093 |
| Grafana | Dashboards. Prometheus is pre-configured as the data source; the "Smart Inventory Overview" dashboard is loaded automatically. Login `admin` / `admin`. | http://localhost:30030 |

## Run

The app must already be running (`kubectl apply -k k8s/`).

```bash
kubectl apply -k monitoring/
kubectl get pods -n monitoring
```

## Alert rules (`prometheus/alert-rules.yml`)

| Alert | Fires when |
|---|---|
| `ServiceDown` | An app pod stops answering `/metrics` for 1 minute |
| `LowStockItems` | At least one product is below its threshold for 30 seconds |
| `HighPodMemory` | A pod in `smart-inventory` uses more than 200Mi for 2 minutes |

See them in Prometheus → Alerts, and in Alertmanager.

## Telegram notifications (one-time setup)

1. In Telegram, open **@BotFather**, send `/newbot`, and follow the steps. Copy the **bot token** it gives you.
2. Add the bot to your team group (or open a chat with it) and send any message, e.g. `hi`.
3. Open `https://api.telegram.org/bot<BOT_TOKEN>/getUpdates` in a browser. Find `"chat":{"id": ...}` and copy the number
   (group IDs are negative, e.g. `-1001234567890`).
4. Put the chat ID in `alertmanager/alertmanager.yml` (`chat_id:`). The chat ID is not a secret.
5. Store the bot token in a Secret. **Never commit the token**:

   ```bash
   kubectl create secret generic alertmanager-telegram -n monitoring --from-literal=bot-token='<BOT_TOKEN>'
   ```

6. Apply again and restart Alertmanager so it reads the token:

   ```bash
   kubectl apply -k monitoring/
   kubectl rollout restart deployment/alertmanager -n monitoring
   ```

### Test it

Open the app dashboard (http://localhost:30080) and set a product's quantity below its threshold.
About 1 minute later (rule wait + Prometheus evaluation + Alertmanager grouping), the bot posts the alert in Telegram;
when you restock, it posts a "resolved" message.

To test `ServiceDown`: `kubectl scale deployment alerts -n smart-inventory --replicas=0`, wait ~1–2 minutes, then scale back to 1.

## On AWS

- Open NodePorts **30090**, **30093** and **30030** in the security group (like 30080).
- Change the Grafana password in `grafana/secret.yaml` before using a public server.
- Prometheus + Grafana + Alertmanager add ~400–600Mi of memory; a `t3.small` (2 GB) may be too small: use `t3.medium`.
