# How to deploy on Kubernetes

This guide shows you how to run the web UI and the proxy in a Kubernetes
cluster, behind your existing ingress. It assumes you are comfortable writing
Deployments, Services and Ingresses.

In Kubernetes, **Network** (direct) mode is the natural fit: the proxy relays to
devices' `adb tcpip` ports. ADB-server mode is possible but awkward, because the
in-pod `adb` server needs LAN and mDNS reach to pair with devices — usually
`hostNetwork: true` on a node in the devices' network.

## Before you begin

- Kubernetes 1.33 or later for the `image` volume used below (beta), or your
  own image built `FROM` a web server with the UI copied in (see the
  [Docker images reference](../reference/docker-images.md#android-device-manager-web)).
- Pod network routes to your devices' IP addresses.
- An ingress controller with TLS and WebSocket support.

## Steps

1. Store the token in a Secret:

   ```bash
   kubectl create secret generic adm-proxy --from-literal=AUTH_TOKEN="$(openssl rand -hex 32)"
   ```

2. Deploy the proxy, with its probes wired up:

   ```yaml
   apiVersion: apps/v1
   kind: Deployment
   metadata: { name: adm-proxy }
   spec:
     replicas: 1
     selector: { matchLabels: { app: adm-proxy } }
     template:
       metadata: { labels: { app: adm-proxy } }
       spec:
         containers:
           - name: proxy
             image: ghcr.io/trexx/android-device-manager-proxy:3.0.2
             ports: [{ containerPort: 8080 }]
             env:
               - { name: START_ADB_SERVER, value: "0" }
               - { name: ALLOWED_SUBNETS, value: "192.168.1.0/24" }
             envFrom: [{ secretRef: { name: adm-proxy } }]
             livenessProbe:  { httpGet: { path: /healthz,  port: 8080 } }
             readinessProbe: { httpGet: { path: /readyz,   port: 8080 } }
             startupProbe:   { httpGet: { path: /startupz, port: 8080 } }
   ```

   `START_ADB_SERVER=0` skips the in-pod adb server, which direct mode doesn't
   use. `/readyz` reports not-ready while `MAX_CONNECTIONS` is reached, so the
   pod sheds new connections when full.

3. Deploy the UI by mounting the data-only web image into a small web server:

   ```yaml
   apiVersion: apps/v1
   kind: Deployment
   metadata: { name: adm-web }
   spec:
     replicas: 1
     selector: { matchLabels: { app: adm-web } }
     template:
       metadata: { labels: { app: adm-web } }
       spec:
         containers:
           - name: web
             image: busybox:stable
             command: ["httpd", "-f", "-p", "8080", "-h", "/www"]
             ports: [{ containerPort: 8080 }]
             volumeMounts:
               - { name: site, mountPath: /www, readOnly: true }
         volumes:
           - name: site
             image:
               reference: ghcr.io/trexx/android-device-manager-web:3.0.2
               pullPolicy: IfNotPresent
   ```

4. Create a Service for each Deployment, then an Ingress on one TLS hostname
   that routes `/connect`, `/adb-server` and `/bookmarks` to the proxy Service
   and everything else to the web Service. Make sure your ingress controller
   allows WebSocket upgrades on the proxy paths and idle connections of at least
   a minute.

## Verify

Open the ingress hostname over `https://`, enter `wss://<hostname>` as the
**Proxy URL** with the token, and [connect a device over the
network](./connect-network.md).

## Related

- [Proxy configuration reference](../reference/proxy-configuration.md)
- [How to put the app behind TLS](./serve-over-tls.md)
