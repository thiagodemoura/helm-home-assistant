# Home Assistant Helm chart

Helm chart that runs [Home Assistant](https://www.home-assistant.io) on a single-node Kubernetes cluster (tested with k3s and Traefik). It bundles the **Lite NVR** custom integration, which is maintained in [thiagodemoura/lite_nvr](https://github.com/thiagodemoura/lite_nvr).

## Requirements

- Kubernetes (k3s recommended) and `kubectl`
- Helm 3
- A StorageClass; by default the chart creates `local-path-retain` using `rancher.io/local-path`

## Install

```sh
git clone git@github.com:thiagodemoura/helm-home-assistant.git
cd helm-home-assistant

helm install home-assistant . \
  --namespace home-assistant --create-namespace \
  --set ingress.host=hass.example.lan

kubectl -n home-assistant rollout status deploy/home-assistant-home-assistant --timeout=10m
```

The first start can take several minutes. Open `http://<node IP>:8123` (host network) or your ingress host and create your account straight away.

## Upgrade and uninstall

```sh
helm upgrade home-assistant . -n home-assistant -f my-values.yaml
helm uninstall home-assistant -n home-assistant
```

The StorageClass keeps the data on disk when the PVC is deleted (`Retain`).

## Configuration

Override values with `--set` or `-f my-values.yaml`. See [values.yaml](values.yaml) for all options.

| Value | Default | Description |
|---|---|---|
| `image.tag` | `""` | Image tag; empty uses `appVersion` |
| `timezone` | `America/Fortaleza` | Container timezone |
| `hostNetwork` | `true` | Needed for mDNS device discovery on the LAN |
| `securityContext.privileged` | `true` | Privileged container |
| `service.port` | `8123` | Service port |
| `ingress.enabled` | `true` | Create an Ingress (Traefik) |
| `ingress.host` | `hassit.aries.lan.net` | Ingress host name |
| `ingress.tls` | `[]` | TLS entries |
| `reverseProxy.trustedProxies` | `[10.42.0.0/16]` | Written to Home Assistant's settings before each start; empty leaves them alone |
| `persistence.existingClaim` | `""` | Use an existing PVC |
| `persistence.storageClassName` | `local-path-retain` | StorageClass for the PVC |
| `persistence.size` | `20Gi` | PVC size |
| `storageClass.create` | `true` | Create the retaining StorageClass |
| `resources` | 250m CPU / 512Mi–2Gi memory | Requests and limits |
| `startupProbe.failureThreshold` | `60` | Start allowance, times 10 s |

## Ingress and reverse proxy

With the ingress enabled, point the host name at your ingress address in DNS. The chart adds `reverseProxy.trustedProxies` to Home Assistant's HTTP settings on each start, so `X-Forwarded-For` from Traefik is accepted. Entries are added, never removed.

## Lite NVR integration

The chart ships the Lite NVR custom component (`files/custom_components/litenvr`) through a ConfigMap and installs it into Home Assistant's `custom_components`. Source, documentation and issues: <https://github.com/thiagodemoura/lite_nvr>.

After install, add it under Settings > Devices & Services > Add Integration > Lite NVR.
